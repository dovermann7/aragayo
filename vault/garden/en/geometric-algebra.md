---
title: Geometric Algebra and Rotors
slug: geometric-algebra
pair: geometric-algebra
domain: mathematics
stage: budding
date: 2026-12-04
updated: 2026-12-04
summary: Unifying inner and outer products into the geometric product, and expressing rotations without matrices via rotors.
tags: [geometric-algebra, clifford-algebra, rotors]
---

Geometric Algebra (GA) unifies the inner product ($a \cdot b$) and outer product ($a \wedge b$) of vectors into a single **geometric product**.[^1]

[^1]: Built from Hermann Grassmann's exterior algebra (1844) and William Clifford's algebra (1878), and revitalized for modern physics by David Hestenes.

$$ab = a \cdot b + a \wedge b$$

Within one coordinate-free algebraic framework, scalars, vectors, bivectors ($e_1 \wedge e_2$), and trivectors operate seamlessly together.

## Rotations via Rotors

Two successive reflections produce a rotation. In Geometric Algebra, a rotation by angle $\theta$ in the plane of unit bivector $\mathbf{B}$ is given by a **rotor** $R$:

$$R = e^{-\mathbf{B}\theta/2} = \cos\frac{\theta}{2} - \mathbf{B}\sin\frac{\theta}{2}, \quad v' = R v \tilde{R}$$

Remarkably, the exact same syntax extends from 2D and 3D space straight into relativistic [[spacetime-curvature|Spacetime Algebra (STA)]].

## Related Notes
- [[topological-invariance|Topological Invariance]]
- [[quantum-epistemology-and-history|Quantum Interpretation Debates and 20th-Century Epistemology]]
