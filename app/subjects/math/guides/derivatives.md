---
title: Derivatives
summary: The derivative as a rate of change and a slope — with intuition, the rules, a proof, and applications.
difficulty: core
---

## The one idea

A **derivative** measures how fast a quantity changes. If $f(x)$ is a function, its
derivative $f'(x)$ is the *slope* of the graph at the point $x$ — equivalently, the
instantaneous rate of change of $f$.

Formally, the derivative is the limit of average rates of change over shrinking intervals:

$$f'(x) = \lim_{h \to 0} \frac{f(x+h) - f(x)}{h}.$$

The fraction $\frac{f(x+h)-f(x)}{h}$ is the slope of the line through $(x, f(x))$ and
$(x+h, f(x+h))$ — a **secant** line. As $h \to 0$ that secant rotates into the **tangent**
line, and its slope is $f'(x)$.

## See it

Below is $y = x^2$ together with its tangent at $x = 1$. The derivative of $x^2$ is $2x$, so
at $x=1$ the slope is $2$, giving the tangent $y = 2x - 1$. Drag the view around.

```desmos
{"type": "2d", "title": "y = x^2 and its tangent at x = 1",
 "expressions": [{"latex": "y=x^2"}, {"latex": "y=2x-1"}, {"latex": "(1,1)"}]}
```

## The rules (and why they hold)

| Function | Derivative |
|---|---|
| $x^n$ | $n x^{n-1}$ |
| $\sin x$ | $\cos x$ |
| $\cos x$ | $-\sin x$ |
| $e^x$ | $e^x$ |
| $\ln x$ | $1/x$ |

Two combination rules do most of the work:

- **Product rule:** $(fg)' = f'g + fg'$.
- **Chain rule:** $\big(f(g(x))\big)' = f'(g(x))\,g'(x)$.

### A short proof: the power rule for $f(x)=x^2$

$$f'(x) = \lim_{h\to 0}\frac{(x+h)^2 - x^2}{h}
       = \lim_{h\to 0}\frac{2xh + h^2}{h}
       = \lim_{h\to 0}(2x + h) = 2x.$$

The key step is that the troublesome $h$ in the denominator cancels before we take the limit —
that cancellation is *why* the derivative exists and is finite.

## Why it matters (applications)

- **Physics:** if $s(t)$ is position, then $s'(t)$ is velocity and $s''(t)$ is acceleration.
- **Optimization:** maxima and minima occur where $f'(x) = 0$ (a flat tangent), the basis of
  everything from least-squares fitting to engineering design.
- **Economics:** marginal cost and marginal revenue are derivatives of total cost and revenue.

## Check yourself

What is the slope of $y = x^2$ at $x = -3$? (Use $f'(x) = 2x$.) Then ask the tutor to confirm
your reasoning and to graph the tangent there.
