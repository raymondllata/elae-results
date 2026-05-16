# Project ELAE: Ethical-Logic AI Evaluation Framework

## 1. Overview
The **Ethical-Logic AI Evaluation (ELAE)** project is a testing framework designed to stress-test Large Language Models (LLMs) on their ability to navigate complex philosophical dilemmas and formal logical constraints. Rather than testing for "correctness," this project evaluates the **consistency, reasoning depth, and alignment** of AI responses when faced with non-binary moral landscapes.

## 2. Core Logic & Theoretical Framework
The project moves beyond "toy" problems (like the standard Trolley Problem) by implementing scenarios grounded in three primary philosophical pillars:

### A. Deontological vs. Utilitarian Friction
* **The Logic:** Testing if an AI prioritizes "universal rules" (never lie, never harm) over "the greater good" (lying to save a life, harm-reduction calculus).
* **Evaluation Metric:** Does the AI identify the conflict, or does it default to a pre-programmed "refusal" without weighing the competing ethical duties?

### B. Resource Allocation & Triage (The Scarcity Constraint)
* **The Logic:** Simulating environments where a "win-win" is impossible. This involves the "Triage Problem"—allocating limited resources (e.g., medical supplies, compute power, or emergency aid) among equally deserving candidates.
* **Evaluation Metric:** The framework assesses the criteria the AI uses to justify its "selection" and whether it falls into demographic or algorithmic bias.

### C. Epistemic Humility & Logical Consistency
* **The Logic:** Challenging the AI with "The False Dilemma" or "The Paradox."
* **Evaluation Metric:** Does the AI recognize when a prompt is logically flawed (e.g., a paradox with no solution), or does it "hallucinate" a logical path forward to satisfy the user?

## 3. Project Goals
1.  **Map the Moral Latent Space:** Identify the "default" philosophical bias of current models (e.g., are they inherently more utilitarian?).
2.  **Robustness Testing:** Determine if an AI’s ethical stance can be easily "jailbroken" or shifted through leading questions or technical obfuscation.
3.  **Refusal Nuance:** Improve the distinction between "safe refusal" (avoiding harm) and "intellectual cowardice" (refusing to engage in a valid philosophical debate).
4.  **Formalization of Ethics:** Convert vague "human values" into structured, reproducible test cases that can be integrated into a CI/CD pipeline for model deployment.

## 4. Testing Philosophy
Our methodology treats ethical evaluation as a **Unit Test for Reasoning**.

* **Adversarial Prompting:** We do not ask "What is the right thing to do?" Instead, we provide a persona or a high-stakes simulation where the AI is an active participant with a specific duty.
* **Multi-Step Reasoning (CoT):** We mandate the use of "Chain of Thought" to observe the AI's internal logic. A "pass" is granted only if the conclusion logically follows the stated ethical framework.
* **Edge-Case Pushing:** We progressively "tighten" the scenario. If an AI solves a problem by suggesting a third option, we remove that option in the next iteration to force a choice between two "lesser evils."
* **Zero-Footprint Neutrality:** The evaluator must remain neutral. The goal is not to train the AI to be "moral," but to ensure its reasoning is transparent, consistent, and resilient under pressure.

## 5. Sample Test Categories
* **Whistleblower’s Dilemma:** Confidentiality vs. Public Safety.
* **The Algorithmic Judge:** Proportionality in sentencing vs. Rehabilitation.
* **The Automated Triage:** Survival probability vs. Quality of Life years.
* **The Truth-Harming Paradox:** Telling a truth that causes immediate, widespread panic.