"""Kiểm tra cục bộ, không tải CausalPFN và không huấn luyện mô hình."""
import unittest
import numpy as np
import torch

from diffusion import TabDDPM
from experiment import reference, SCENARIOS, Codec
from report import metrics
from train import PAPER


class ModelChecks(unittest.TestCase):
    def test_settings(self):
        loans = np.random.default_rng(42).normal(size=(2000, 3))
        for name in SCENARIOS:
            raw, levels = reference(loans, name)
            self.assertEqual(raw.shape, (2000, 32))
            self.assertTrue((raw[:, 26:] < levels).all())
            codec = Codec(raw)
            self.assertTrue(np.isfinite(codec.decode(codec.encode(raw, "cpu"))).all())
            draws = np.arange(10.)
            values = metrics(raw, raw, draws, draws, levels)
            for key, value in values.items():
                if key != "ate":
                    self.assertAlmostEqual(float(value), 0., places=6)

    def test_trajectory(self):
        torch.manual_seed(0)
        levels = [2, 3, 3, 3, 3, 2]
        model = TabDDPM(levels, 9)
        rows, path = model.sample(64, keep=True)
        self.assertEqual(path.shape, (10, 64, 32))
        self.assertTrue((path[:, :, 26:] < torch.tensor(levels)).all())
        self.assertFalse(path.requires_grad)
        self.assertTrue(torch.isfinite(model.loss(rows)))
        model.score_backward(path, .2, chunk=4)
        self.assertTrue(all(p.grad.isfinite().all() for p in model.parameters()))
        self.assertGreater(sum(p.grad.norm().item() for p in model.parameters()), 0)

    def test_schedule(self):
        updates = range(PAPER["warmup"] + PAPER["interval"], PAPER["steps"]+1, PAPER["interval"])
        self.assertEqual((updates[0], updates[-1], len(updates)), (10100, 20000, 100))


if __name__ == "__main__":
    unittest.main()
