---
title: Probability
summary: Sample spaces, conditional probability, independence, and Bayes' theorem — with a worked example.
difficulty: core
---

## Sample spaces and events

A **sample space** $S$ is the set of all possible outcomes; an **event** is a subset of $S$.
For a fair die, $S = \{1,2,3,4,5,6\}$ and "even" is $\{2,4,6\}$ with probability
$\frac{3}{6} = \frac12$. For equally likely outcomes,
$$P(A) = \frac{|A|}{|S|}.$$

## Combining events

- **Complement:** $P(\text{not } A) = 1 - P(A)$.
- **Union:** $P(A \cup B) = P(A) + P(B) - P(A\cap B)$.
- **Independence:** $A$ and $B$ are independent iff $P(A\cap B) = P(A)\,P(B)$.

## Conditional probability and Bayes' theorem

The probability of $A$ *given* that $B$ happened:
$$P(A\mid B) = \frac{P(A\cap B)}{P(B)}.$$
Rearranging gives **Bayes' theorem**, which flips the condition:
$$P(A\mid B) = \frac{P(B\mid A)\,P(A)}{P(B)}.$$

### Worked example: a medical test

A disease affects $1\%$ of people. A test is $99\%$ accurate both ways. You test positive — how
worried should you be? Let $D$ = has disease, $+$ = positive test.
$$P(D\mid +) = \frac{P(+\mid D)P(D)}{P(+)}
= \frac{(0.99)(0.01)}{(0.99)(0.01) + (0.01)(0.99)} = 0.5.$$
Only a **50%** chance — because the disease is rare, false positives are as common as true
ones. This counterintuitive result is why Bayes' theorem matters.

## Application

Spam filters, diagnostics, and machine-learning classifiers all update beliefs from evidence
using exactly this rule.
