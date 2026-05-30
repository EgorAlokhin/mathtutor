---
title: Statistics
summary: Describing data (mean, variance), the normal distribution, and the logic of hypothesis testing.
difficulty: core
---

## Describing data

- **Mean** (average): $\bar{x} = \frac{1}{n}\sum_{i=1}^n x_i$.
- **Variance** (spread): $s^2 = \frac{1}{n-1}\sum_{i=1}^n (x_i - \bar{x})^2$; the **standard
  deviation** $s$ is its square root and is in the same units as the data.
- **Median** and **mode** describe the centre differently; the median resists outliers.

## The normal distribution

Many measurements cluster in a symmetric bell curve, the **normal distribution** $N(\mu,
\sigma^2)$. About $68\%$ of values lie within one standard deviation of the mean, $95\%$ within
two. The **Central Limit Theorem** explains its ubiquity: averages of many independent effects
tend toward a normal shape regardless of the original distribution.

## Hypothesis testing — the logic

We test a **null hypothesis** $H_0$ (e.g. "this coin is fair"). We compute how surprising the
data would be *if $H_0$ were true* — the **p-value**. A small p-value (commonly $< 0.05$) means
the data would be unlikely under $H_0$, so we reject it.

Crucially, a hypothesis test never *proves* $H_0$; it only measures evidence against it, and a
"significant" result is not the same as a large or important effect.

## Application

A/B tests, clinical trials, and quality control all use this framework to decide whether an
observed difference is real signal or plausible noise.
