---
title: Linear algebra
summary: Vector spaces, matrices as transformations, and what eigenvalues and eigenvectors really mean.
difficulty: advanced
---

## Vectors and vector spaces

A **vector** is an object you can add to another and scale by a number. A **vector space** is a
set closed under these two operations (with the usual rules). The plane $\mathbb{R}^2$ and the
set of all polynomials are both vector spaces.

A **basis** is a minimal set of vectors whose linear combinations produce the whole space; the
number of basis vectors is the **dimension**.

## Matrices as transformations

An $m\times n$ matrix $A$ is a **linear transformation** sending vectors in $\mathbb{R}^n$ to
$\mathbb{R}^m$ via $\mathbf{x}\mapsto A\mathbf{x}$. "Linear" means it respects addition and
scaling:
$$A(\mathbf{u}+\mathbf{v}) = A\mathbf{u} + A\mathbf{v}, \qquad A(c\mathbf{v}) = cA\mathbf{v}.$$
Geometrically, matrices rotate, stretch, shear, and project space — the columns of $A$ are
exactly where the standard basis vectors land.

## Eigenvalues and eigenvectors

An **eigenvector** $\mathbf{v}$ of $A$ is a nonzero vector whose *direction* is unchanged by
$A$ — it is only scaled:
$$A\mathbf{v} = \lambda \mathbf{v}.$$
The scale factor $\lambda$ is the **eigenvalue**. Eigenvectors are the "axes" along which the
transformation acts by pure stretching. Finding them means solving $\det(A - \lambda I) = 0$
for $\lambda$, then solving $(A-\lambda I)\mathbf{v} = \mathbf{0}$.

When a matrix has a full set of eigenvectors it is **diagonalizable**: in the eigenvector
basis the transformation is just independent scalings, which makes powers $A^k$, differential
equations, and many algorithms dramatically simpler.

## Application

Eigenvectors power Google's PageRank, principal component analysis in data science, the normal
modes of vibrating systems, and the stationary states of quantum mechanics.
