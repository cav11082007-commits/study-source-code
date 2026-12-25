"""TabDDPM hỗn hợp và gradient quỹ đạo của Algorithm 1."""
import math
import torch
from torch import nn
from torch.nn import functional as F


class TabDDPM(nn.Module):
    def __init__(self, levels, steps):
        super().__init__()
        self.steps = steps
        grid = torch.arange(steps + 1, dtype=torch.float64)
        curve = torch.cos((grid / steps + .008) / 1.008 * math.pi / 2).square()
        alpha = torch.cat([torch.ones(1), (curve[1:] / curve[:-1]).clamp(min=.001)])
        self.register_buffer("alpha", alpha.float())
        self.register_buffer("bar", alpha.cumprod(0).float())
        freq = torch.exp(-math.log(10000) * torch.arange(64) / 64)
        phase = grid.float()[:, None] * freq
        self.register_buffer("time", torch.cat([phase.cos(), phase.sin()], 1))
        valid = torch.arange(3) < torch.tensor(levels)[:, None]
        self.register_buffer("valid", valid)
        self.register_buffer("uniform", valid.float() / valid.sum(1, keepdim=True))
        self.register_buffer("codes", torch.arange(3))
        # Sáu cột rời rạc, tối đa ba lớp mỗi cột. Lớp đệm luôn có xác suất 0.
        self.net = nn.Sequential(nn.Linear(26 + 18 + 128, 256), nn.ReLU(),
                                 nn.Linear(256, 256), nn.ReLU(), nn.Linear(256, 26 + 18))

    def onehot(self, ids):
        return (ids.unsqueeze(-1) == self.codes).float()

    @staticmethod
    def draw(p):
        u = torch.rand_like(p[..., :1])
        return ((u >= p[..., :1]).float() + (u >= 1 - p[..., 2:]).float()).squeeze(-1)

    def forward(self, rows, t):
        c = self.onehot(rows[:, 26:])
        h = torch.cat([rows[:, :26], c.flatten(1), self.time[t]], 1)
        out = self.net(h)
        logits = out[:, 26:].reshape(-1, 6, 3).masked_fill(~self.valid, -torch.inf)
        return out[:, :26], logits.softmax(-1)

    def posterior(self, current, clean, t):
        # q(c_{t-1} | c_t, c_0) theo Bayes, thay c_0 bằng dự đoán khi sinh.
        prev = self.bar[t - 1, None, None]
        a = self.alpha[t, None, None]
        prior = prev * clean + (1 - prev) * self.uniform
        likelihood = a * current + (1 - a) * self.uniform
        product = prior * likelihood
        return product / product.sum(-1, keepdim=True).clamp_min(1e-30)

    def loss(self, rows):
        t = torch.randint(1, self.steps + 1, (len(rows),), device=rows.device)
        b = self.bar[t, None]
        x, c = rows[:, :26], self.onehot(rows[:, 26:])
        eps = torch.randn_like(x)
        xt = b.sqrt()*x + (1-b).sqrt()*eps
        ct = self.draw(b[..., None]*c + (1-b[..., None])*self.uniform)
        noise, clean = self(torch.cat([xt, ct], 1), t)
        q = self.posterior(self.onehot(ct), c, t)
        p = self.posterior(self.onehot(ct), clean, t)
        kl = q * (q.clamp_min(1e-30).log() - p.clamp_min(1e-30).log())
        return F.mse_loss(noise, eps) + self.steps * kl.sum(-1).mean()

    def transition(self, rows, t):
        noise, clean = self(rows, t)
        a, b, prev = self.alpha[t, None], self.bar[t, None], self.bar[t-1, None]
        x0 = ((rows[:, :26] - (1-b).sqrt()*noise) / b.sqrt()).clamp(-5.2, 5.2)
        mean = ((1-a)*prev.sqrt()*x0 + a.sqrt()*(1-prev)*rows[:, :26]) / (1-b)
        # Phương sai cố định beta_t, dương cả ở t=1.
        return mean, (1-a).sqrt(), self.posterior(self.onehot(rows[:, 26:]), clean, t)

    @torch.no_grad()
    def sample(self, n, keep=False):
        device = self.bar.device
        x = torch.randn(n, 26, device=device)
        c = self.draw(self.uniform.expand(n, -1, -1))
        rows = torch.cat([x, c], 1)
        path = rows.new_empty((self.steps+1, n, 32)) if keep else None
        if keep:
            path[-1].copy_(rows)
        for i in range(self.steps, 0, -1):
            t = torch.full((n,), i, device=device, dtype=torch.long)
            mean, sd, p = self.transition(rows, t)
            rows = torch.cat([mean + sd*torch.randn_like(mean), self.draw(p)], 1)
            if keep:
                path[i-1].copy_(rows)
        return rows, path

    def score_backward(self, path, multiplier, chunk=8):
        # Tính lại log P(Z) theo từng đoạn với trạng thái cố định, trước optimizer.step.
        # Bỏ hằng số log mật độ Gaussian không phụ thuộc tham số mạng.
        for start in range(1, self.steps+1, chunk):
            end = min(start+chunk, self.steps+1)
            t = torch.arange(start, end, device=path.device).repeat_interleave(path.size(1))
            current = path[start:end].flatten(0, 1)
            target = path[start-1:end-1].flatten(0, 1)
            mean, sd, p = self.transition(current, t)
            log_num = -.5 * ((target[:, :26]-mean)/sd).square().sum()
            chosen = p.gather(-1, target[:, 26:].long().unsqueeze(-1))
            log_cat = chosen.clamp_min(1e-30).log().sum()
            (multiplier * (log_num + log_cat)).backward()
