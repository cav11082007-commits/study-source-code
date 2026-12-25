"""Unit tests on artificial values only."""
import unittest
import numpy as np
import torch
from model import Mosaic, mix, objective, sample
from prior import Scale, graph_table
from run import vote


class Checks(unittest.TestCase):
    def setUp(self):
        torch.manual_seed(123)
        self.net = Mosaic(32, 2, 4)
        self.levels = torch.tensor([0, 3, 2])
        self.ctx = torch.randn(12, 3)
        self.ctx[:, 1:] = torch.randint(2, (12, 2)).float()
        self.ctx[0, :2] = torch.nan

    def test_mixture(self):
        self.assertEqual(mix(0), (1., 0., 0.))
        self.assertEqual(mix(1), (0., 0., 1.))
        self.assertAlmostEqual(sum(mix(.2)), 1.)

    def test_gradients(self):
        x = self.ctx[1:5]
        loss = objective(self.net, self.ctx, x, self.levels, torch.ones_like(x).bool(), .4, 4)
        loss.backward()
        self.assertTrue(torch.isfinite(loss))
        for p in self.net.parameters():
            if p.grad is not None:
                self.assertTrue(p.grad.isfinite().all())

    def test_cache(self):
        x = self.ctx[1:4]
        mask = x == 0
        memory = self.net.encode(self.ctx, self.levels)
        first = self.net(self.ctx, x, self.levels, mask, .4)
        second = self.net(None, x, self.levels, mask, .4, memory)
        for a, b in zip(first, second):
            torch.testing.assert_close(a, b)

    def test_inference(self):
        query = self.ctx[:4].clone()
        query[1, 1] = torch.nan
        memory = self.net.encode(self.ctx, self.levels)
        for impute in (False, True):
            out = sample(self.net, memory, query, self.levels, 4, impute)
            self.assertTrue(out.isfinite().all())
            self.assertTrue((out[:, 1:] < self.levels[1:]).all())
            seen = query.isfinite()
            torch.testing.assert_close(out[seen], query[seen])

    def test_scale_and_vote(self):
        data = self.ctx.numpy()
        levels = self.levels.numpy()
        scale = Scale(data, levels)
        self.assertTrue(np.isnan(scale.apply(data)[0, 0]))
        votes = np.array([[[1., 1., 0.]], [[3., 2., 1.]]])
        actual = vote(votes, np.array([[0., 2., 0.]]), levels)
        np.testing.assert_equal(actual, [[2., 2., 0.]])

    def test_prior(self):
        x, levels = graph_table(128, 5)
        self.assertEqual(x.shape, (128, 6))
        self.assertEqual(len(levels), 6)
        self.assertTrue(np.isfinite(x).all())


if __name__ == "__main__":
    unittest.main()
