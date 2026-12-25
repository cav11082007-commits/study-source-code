"""TabMosaic, sections 3–4. One table per forward pass. Rows × columns × width."""
import math
import torch
from torch import nn
from torch.nn import functional as F
from torch.utils.checkpoint import checkpoint

MASK = 200
TARGET, OBSERVED, MISSING = 0, 1, 2


def sigma(t):
    lo = .002 ** (1/7)
    return (lo + t * (80 ** (1/7) - lo)) ** 7 if t else 0.


def mix(t):
    # GIDD: clean, uniform over the legal levels, MASK.
    c = (2/9) * math.sqrt(t * (1-t))
    return (1-t)/(1+c), c/(1+c), t/(1+c)


class Attention(nn.Module):
    def __init__(self, d, heads):
        super().__init__()
        self.h = heads
        self.norm = nn.LayerNorm(d)
        self.qkv = nn.Linear(d, 3*d)
        self.out = nn.Linear(d, d)
        self.ff = nn.Sequential(nn.LayerNorm(d), nn.Linear(d, 2*d),
                                nn.GELU(), nn.Linear(2*d, d))

    def forward(self, x, cached=None):
        n, length, d = x.shape
        q, k, v = self.qkv(self.norm(x)).reshape(n, length, 3, self.h, d//self.h).unbind(2)
        q = F.rms_norm(q.transpose(1, 2), (d//self.h,)).to(v.dtype)
        if cached is not None:
            k, v = cached
        else:
            k = F.rms_norm(k.transpose(1, 2), (d//self.h,)).to(v.dtype)
            v = v.transpose(1, 2)
        z = F.scaled_dot_product_attention(q, k, v)
        x = x + self.out(z.transpose(1, 2).reshape(n, length, d))
        return x + self.ff(x), (k, v)


class Block(nn.Module):
    def __init__(self, d, heads):
        super().__init__()
        self.row = Attention(d, heads)
        self.col = Attention(d, heads)

    def forward(self, x, memory=None):
        x, _ = self.row(x)
        x, kv = self.col(x.transpose(0, 1), memory)
        return x.transpose(0, 1), kv

    def pair(self, context, query):
        context, kv = self(context)
        return context, self(query, kv)[0]


class Mosaic(nn.Module):
    def __init__(self, width, depth, heads):
        super().__init__()
        self.numeric = nn.Linear(1, width)
        self.category = nn.Embedding(MASK+1, width)
        self.state = nn.Embedding(3, width)
        self.register_buffer("freq", torch.logspace(0, 3, width//2))
        self.time = nn.Sequential(nn.Linear(width, width), nn.SiLU(), nn.Linear(width, width))
        self.layers = nn.ModuleList(Block(width, heads) for _ in range(depth))
        self.norm = nn.LayerNorm(width)
        self.reg = nn.Linear(width, 1)
        self.cls = nn.Linear(width, MASK)

    def embed(self, x, levels, state, t):
        cat = levels > 0
        target = state == TARGET
        z = torch.where(state == MISSING, cat.float()*MASK, x)
        ids = z.long().clamp(0, MASK)
        z = torch.where(target, z / math.sqrt(1+sigma(t)**2), z)
        h = torch.where(cat[None, :, None], self.category(ids), self.numeric(z[..., None]))
        angle = self.freq * t
        time = self.time(torch.cat([angle.sin(), angle.cos()]))
        return h + self.state(state) + target[..., None] * time

    def encode(self, context, levels):
        h = self.embed(torch.nan_to_num(context), levels, torch.isnan(context).long()+1, 0.)
        memory = []
        for layer in self.layers:
            h, kv = layer(h)
            memory.append(kv)
        return memory

    def forward(self, context, z, levels, target, t, memory=None):
        h = self.embed(z, levels, (~target).long(), t)
        if memory is None:
            c = self.embed(torch.nan_to_num(context), levels, torch.isnan(context).long()+1, 0.)
            for layer in self.layers:
                c, h = checkpoint(layer.pair, c, h, use_reentrant=False)
        else:
            for layer, kv in zip(self.layers, memory):
                h, _ = layer(h, kv)
        h = self.norm(h)
        s = sigma(t)
        clean = z/(1+s*s) + s/math.sqrt(1+s*s)*self.reg(h).squeeze(-1).float()
        cat = levels > 0
        logits = self.cls(h[:, cat]).float()
        valid = torch.arange(MASK, device=z.device) < levels[cat, None]
        return clean, logits.masked_fill(~valid, -torch.inf).softmax(-1)


def corrupt(x, levels, target, t):
    a, u, _ = mix(t)
    y = x + sigma(t)*torch.randn_like(x)
    cat = levels > 0
    flip = torch.rand_like(x[:, cat])
    random_level = (torch.rand_like(flip)*levels[cat]).floor()
    y[:, cat] = torch.where(flip < a, x[:, cat], torch.where(flip < a+u, random_level, MASK))
    return torch.where(target, y, x)


def discrete_loss(x, z, p, n, t):
    # GIDD continuous-time KL and importance correction. MASK has equal mass.
    a, u, _ = mix(t)
    c = (2/9)*math.sqrt(t*(1-t))
    truth = F.one_hot(x.long(), MASK).float()
    valid = torch.arange(MASK, device=x.device) < n[:, None]
    added = valid * (u/n[:, None])
    q = a*truth + added
    pred = a*p + added
    logratio = q.clamp_min(1e-30).log() - pred.clamp_min(1e-30).log()
    kl = (q*logratio).sum(-1)
    ratio = logratio.gather(-1, z.long().clamp(max=MASK-1)[..., None]).squeeze(-1)
    ratio = torch.where(z == MASK, 0., ratio)
    uniform_weight = .5/(t*(1-t))
    clean_weight = uniform_weight*c/((1-t)*n+c)
    w = torch.where(z == MASK, 2*uniform_weight, torch.where(z == x, clean_weight, uniform_weight))
    return w * (kl + torch.expm1(ratio) - ratio)


def objective(net, context, x, levels, target, t, copies):
    x = x.repeat(copies, 1)
    target = target.repeat(copies, 1)
    z = corrupt(x, levels, target, t)
    clean, p = net(context, z, levels, target, t)
    cat = levels > 0
    loss = (clean-x).square() * (1+sigma(t)**-2)
    if p.shape[1]:
        loss[:, cat] = discrete_loss(x[:, cat], z[:, cat], p, levels[cat], t)
    return (loss*target).sum()/target.sum().clamp_min(1)


def reverse_cat(z, p, n, t, s):
    # Bayes with Q(s,t) = alpha(t)/alpha(s) I + shared noise.
    a, u, m = mix(t)
    prev, unif, mask = mix(s)
    r = a/prev
    legal = torch.arange(MASK, device=z.device) < n[:, None]
    prior = prev*p + legal*(unif/n[:, None])
    prior = F.pad(prior, (0, 1), value=mask)
    base = torch.where(z == MASK, m-r*mask, (u-r*unif)/n)
    likelihood = base.clamp_min(0)[..., None] + r*F.one_hot(z.long(), MASK+1)
    weights = prior*likelihood
    # Gumbel-max avoids an explicit normalization.
    return (weights.log() - torch.empty_like(weights).exponential_().log()).argmax(-1).float()


@torch.no_grad()
def sample(net, memory, query, levels, steps, impute=False):
    target = torch.isnan(query)
    cat = levels > 0
    start = .5 if impute else 1.
    z = torch.where(target, torch.where(cat, MASK, sigma(1)*torch.randn_like(query)), query)
    if impute:
        init, _ = net(None, z, levels, target, 1., memory)
        z = torch.where(target & ~cat, init + sigma(start)*torch.randn_like(z), z)
    for i in range(steps, 0, -1):
        t, s = start*i/steps, start*(i-1)/steps
        clean, p = net(None, z, levels, target, t, memory)
        ratio = sigma(s)/sigma(t)
        if impute:
            new = clean + ratio**2*(z-clean) + sigma(s)*math.sqrt(1-ratio**2)*torch.randn_like(z)
        else:
            new = clean + ratio*(z-clean)
        if p.shape[1]:
            new[:, cat] = reverse_cat(z[:, cat], p, levels[cat], t, s)
        z = torch.where(target, new, query)
    return z
