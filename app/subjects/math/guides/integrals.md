---
title: Integrals
summary: The integral as accumulated area, and the Fundamental Theorem linking it to derivatives.
difficulty: core
---

## Area under a curve

The definite integral $\displaystyle\int_a^b f(x)\,dx$ is the (signed) area between the graph of
$f$ and the $x$-axis from $x=a$ to $x=b$. We build it by slicing the region into thin
rectangles of width $\Delta x$, adding their areas $f(x_i)\,\Delta x$, and letting the slices
shrink:
$$\int_a^b f(x)\,dx = \lim_{n\to\infty}\sum_{i=1}^{n} f(x_i)\,\Delta x.$$

## The Fundamental Theorem of Calculus

Integration and differentiation are inverse operations. If $F' = f$, then
$$\int_a^b f(x)\,dx = F(b) - F(a).$$
This is remarkable: to add up infinitely many infinitesimal slices, you only need an
**antiderivative** evaluated at two endpoints. Example:
$$\int_0^2 x^2\,dx = \left[\tfrac{x^3}{3}\right]_0^2 = \tfrac{8}{3}.$$

## Why the theorem is true (idea)

Let $A(x) = \int_a^x f(t)\,dt$ be the area so far. Growing $x$ by a tiny $h$ adds a sliver of
area $\approx f(x)\,h$, so $A'(x) = f(x)$. Thus $A$ is an antiderivative of $f$, and evaluating
it from $a$ to $b$ gives the total — that is the theorem.

## Application

Distance is the integral of speed; total charge is the integral of current; probability is the
integral of a density. Anything that accumulates is an integral.
