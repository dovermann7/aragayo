---
title: 공간대수학(Geometric Algebra)과 로터
slug: geometric-algebra
pair: geometric-algebra
domain: mathematics
stage: budding
date: 2026-12-04
updated: 2026-12-04
summary: 내적과 외적을 하나의 기하곱으로 통합하는 클리퍼드·공간대수학의 핵심 아이디어와, 행렬 없이 회전을 표현하는 로터(Rotor) 정리.
tags: [공간대수학, 기하대수, 로터, 클리퍼드대수]
---

공간대수학(Geometric Algebra, GA)은 벡터의 내적($a \cdot b$)과 외적($a \wedge b$)을 하나의 **기하곱(Geometric Product)**으로 통합합니다.[^1]

[^1]: 헤르만 그라스만(1844)의 외대수와 윌리엄 클리퍼드(1878)의 대수를 데이비드 헤스테네스가 현대 물리학의 통합 언어로 재정립했습니다.

$$ab = a \cdot b + a \wedge b$$

이 단순한 통합 덕분에 점(스칼라), 선(벡터), 면(바이벡터 $e_1 \wedge e_2$), 부피(트라이벡터)를 동일한 대수 체계 안에서 좌표축에 의존하지 않고 다룰 수 있습니다.

## 로터(Rotor)에 의한 회전

두 번의 반사는 하나의 회전을 만듭니다. 공간대수학에서 각도 $\theta$만큼의 회전은 복소수나 쿼터니언을 일반화한 **로터** $R$로 표현됩니다.

$$R = e^{-\mathbf{B}\theta/2} = \cos\frac{\theta}{2} - \mathbf{B}\sin\frac{\theta}{2}, \quad v' = R v \tilde{R}$$

이 표현은 2차원, 3차원, 나아가 상대론적 시공간([[spacetime-curvature|시공간 대수, STA]])까지 동일한 문법으로 확장된다는 놀라운 아름다움을 지닙니다.

## 연결되는 사유
- [[topological-invariance|위상적 불변량]]
- [[quantum-epistemology-and-history|양자역학의 해석 논쟁과 20세기 인식론]]
