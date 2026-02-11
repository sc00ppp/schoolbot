# Course Knowledge Base Summary

## Quick Reference for Tutoring

### Your Courses
- **CS 5805: Machine Learning** (Prof. Flammia) - Focus on classical ML methods, mathematical foundations
- **CS 5804: Introduction to AI** (Prof. Cho) - Focus on AI concepts, search algorithms, intelligent agents

### Current Priorities
1. **ML Homework (Due: Feb 9, 2026)** - Linear Regression assignment
2. **AI Test Preparation** - Lectures 1-6 material

---

## Topic Overlap Map

| Topic | ML Coverage | AI Coverage | Notes |
|-------|-------------|-------------|-------|
| **Gradient Descent** | L4 (core learning method) | L6 (local search) | SAME CONCEPT - different framing |
| **Optimization** | RSS minimization, convex functions | Hill climbing, simulated annealing | ML: analytical + iterative; AI: heuristic search |
| **Heuristics** | Feature engineering, regularization | A* search, admissible heuristics | Different applications of "smart shortcuts" |
| **State Spaces** | Feature spaces, model complexity | Search state graphs | Similar mathematical structures |
| **Rational Decision Making** | Minimize loss/error | Maximize expected utility | Same goal, different vocabulary |
| **Local vs Global Optima** | Bias-variance, overfitting | Local maxima in search | Same challenge |

---

## ML Course (CS 5805) - Topic Summary

### Lecture 1: Introduction
- **Instructor**: Prof. Steve Flammia
- ML = "programming without explicit instruction"
- **Three types**: Supervised, Unsupervised, Reinforcement Learning
  - Supervised: labeled input-output pairs (facial recognition, housing prices)
  - Unsupervised: only inputs, identify patterns (forecasting, stock patterns)
  - Reinforcement: evaluative feedback only (AlphaGo/Alpha0, self-driving cars)
- Self-supervised learning (LLMs, foundation models) - coined by Yann LeCun
- **Key trends**:
  1. **Bitter Lesson** (Rich Sutton): More data + compute > clever algorithms
  2. **Media Convergence**: Training on text, code, images, video improves all
  3. **Knowledge Engineering**: Prompt engineering, domain constraints
  4. **Human Element**: Guardrails, safety, bias, human-in-the-loop
- **When NOT to use ML**:
  - Data not plentiful
  - First-principles models available (e.g., physics equations)
  - Fast deterministic algorithms exist (sorting, shortest path)
  - Unlikely errors are costly (rocket launches)
- Python libraries: numpy, matplotlib, pandas, scikit-learn, PyTorch, NLTK
- **Prerequisites** (informal): differential calculus, linear algebra, probability theory

### Lecture 2: Linear Regression I
- **Problem**: Predict continuous y from x, minimize deviations
- **Example**: NYC Taxi Fare Prediction (Kaggle dataset, 55M → 1M rows)
- **RSS (Residual Sum of Squares)**: `RSS = sum((yi - predicted)^2)`
  - Why squared? Convenient, differentiable, closed-form solution
  - "The bitter lesson: do something convenient, let data solve it"
- **Solution**: `beta_hat = (X'X)^(-1) X'y`
- **Hat Matrix**: `H = X(X'X)^(-1)X'`
  - Symmetric and idempotent (projection matrix)
  - Diagonal elements = leverage of each point
  - H_ij = rate at which i-th fitted value changes with j-th observation
- **Feature engineering**:
  - Temporal: time of day, weekday/weekend, holidays
  - Spatial: Great circle distance (Haversine), Euclidean, Manhattan distance
  - Always get familiar with data first! Plot distributions, check for outliers
- **Data quality**: Zero passengers = possibly valid (transporting items); 208 passengers = error
- **Correlation matrices**: Identify which features correlate with target

### Lecture 3: Linear Regression II
- **Gram-Schmidt Orthogonalization** - successive regression, avoids explicit matrix inverse
- **Geometric interpretation**: residual orthogonal to column space of X
- **Invertibility issues**:
  - Rank deficiency when features are linearly dependent
  - Example: 12-hour time + AM/PM + 24-hour time = redundant columns
  - Solution: pseudo-inverse (Moore-Penrose) or drop redundant features
- **CRITICAL INSIGHT**: "Linear in parameters, not functional form"
  - Can learn: y = β₀ + β₁x² + β₂cos(x) ✓ (linear in βs)
  - Cannot learn: y = β₀ + β₁β₂x ✗ (product of βs)
  - This is why linear regression is so powerful!
- **Regularization** (shrinkage methods):
  - **Ridge (L2)**: `beta_hat = (X'X + lambda*I)^(-1) X'y`
    - Shrinks all coefficients, never zeros them
    - Smooths inversion, always invertible
  - **LASSO (L1)**: minimize RSS + λΣ|βⱼ|
    - Produces **sparse** solutions (feature selection)
    - Geometrically: L1 ball has corners → solutions often at corners (zeros)
    - Prof prefers LASSO for interpretability
- **One-hot encoding**: for categorical variables (months, etc.)
- **Interpolated encoding**: for cyclic variables, use sin/cos (e.g., calendar month)

### Lecture 4: Linear Regression III
- **Leverage & Influence**:
  - **Leverage** = unusual X values (diagonal of H), potential to influence
    - High leverage point along pattern = low influence
  - **Influence** = actually affects model (Cook's distance, DFFITS)
    - High leverage point NOT on pattern = high influence
  - "High leverage != high influence, but high influence => high leverage"
- **Data Splitting**:
  - **Train/Test**: Basic, but prone to unlucky splits (e.g., alphabetically sorted data)
  - **Train/Validation/Test**: Tune on validation, report on test, "test set over my dead body"
  - **K-fold Cross-Validation**: Each fold gets to be test set, average metrics
    - Leave-one-out = K equals N (jackknife estimator)
- **Metrics**: RSS, TSS, MSE, R² = 1 - RSS/TSS (explained variance ratio)
- **Gradient Descent**:
  - `theta = theta - alpha * gradient(Loss)`
  - Learning rate α typically 0.01 or 0.001
  - Use MSE (not RSS) so learning rate doesn't depend on N
  - Stop when: max iterations OR small delta
- **Bias-Variance Tradeoff**:
  - High bias = underfitting (too simple, assumptions wrong)
  - High variance = overfitting (too complex, learning noise)
  - "Horses not zebras" - always think bias-variance first
- **Double Descent** (advanced):
  - Test error: decreases → increases → decreases again
  - Happens at extreme overparameterization with regularization
  - Min-norm solutions in huge parameter space are "less flexible"
  - Paper: Belkin, Hsu, Ma, Mandel
  - **Don't design for this** - aim for normal bias-variance sweet spot first

### Lecture 5: Classification I (Logistic Regression)
- **Model complexity philosophy** (from transcript):
  - 1-parameter functions can encode anything (Pianta Dosi paper)
  - "With 4 parameters I can fit an elephant" - Fermi/von Neumann
  - Counting parameters ≠ model complexity (Kolmogorov complexity)
- **Classification vs Regression**:
  - Regression: continuous output
  - Classification: discrete output (pass/fail, spam/not spam, diagnosis)
  - Features can still be continuous or discrete
- **Logistic Regression**:
  - P(y=1|x) = σ(w'x) = 1/(1 + e^(-w'x))
  - σ(z) crosses 0.5 at z=0 (decision boundary = hyperplane where w'x = 0)
- **Log-odds ratio is LINEAR**: log(P(y=1)/P(y=0)) = w'x
  - This is why logistic regression is "faking classification with regression"
- **Training**: No closed form! Use gradient descent
  - Log-likelihood (cross-entropy) is convex (bowl-shaped)
  - Singularity at boundaries (log(0) undefined) - handled by libraries
- **Example**: Predicting pass/fail from hours studied
  - w = [-3, 2], threshold at 0.5
  - Z = -3 + 2*(hours), classify 1 if σ(Z) > 0.5
- **Separating hyperplane**:
  - In 2D = line, in higher dimensions = hyperplane
  - Any data can be linearly separated in high enough dimensions (kernel trick)
- **Real example**: Framingham Heart Study - predicting heart disease from risk factors
- **Next**: Multi-class classification

### Professor's Key Quotes & Insights (from lecture recordings)

> "Linear regression is foundational. If you're stuck or lost, come to office hours NOW - it's not going to get better from here."

> "If you torture the data enough, it will confess." (on overfitting)

> "The bitter lesson: more data can often just trump extremely clever ideas."

> "You are the pilot. The LLM is the co-pilot. If it makes a mistake, you are still responsible."

> "Hat means estimate. Always."

> "Horses not zebras" - always think of the common case first (bias-variance), not exotic phenomena (double descent)

**Practical Wisdom**:
- Start with simpler models, add complexity as needed (Occam's razor)
- Always get familiar with data before modeling - plot distributions, check for outliers
- Never train on test data. NEVER. "Over my dead body."
- Don't hand-draw figures - use LaTeX (tiks) or LLMs
- Use cross-validation to avoid unlucky train/test splits
- Feature engineering is creative - "limited only by imagination"
- scikit-learn handles most implementation details

---

## AI Course (CS 5804) - Topic Summary

### Lecture 1: What is AI?
- Four approaches: Think/Act like Humans, Think/Act Rationally
- Turing Test, Cognitive Science
- Real-world AI impacts: Economy, Politics, Law, Labor, Education

### Lecture 2: Intelligent Agents
- **Rational decision**: maximize expected utility given information
- **Agent**: perceives environment (sensors) and acts (actuators)
- **PEAS Framework**: Performance, Environment, Actuators, Sensors
- **Environment Types**: Observable/Partially, Deterministic/Stochastic, Episodic/Sequential, Static/Dynamic, Discrete/Continuous
- **Agent Types**:
  1. Simple Reflex Agent
  2. Model-Based Reflex Agent
  3. Goal-Based Agent
  4. Utility-Based Agent
  5. Learning Agent

### Lecture 3: Uninformed Search
- **Search Problem**: state space, successor function, start state, goal test
- **State Space Graph vs Search Tree**
- **Algorithms**:
  - **DFS**: Stack (LIFO), O(b^m) time/space, not optimal
  - **BFS**: Queue (FIFO), O(b^s) time/space, optimal for unit costs
  - **IDS**: Combines DFS memory with BFS optimality
  - **UCS**: Priority queue by path cost, optimal, O(b^(C*/epsilon))

### Lecture 4: Informed Search
- **Heuristic h(n)**: estimate of cost from n to goal
- **Greedy Search**: Expands by h(n) only - not optimal
- **A* Search**: `f(n) = g(n) + h(n)` (path cost + heuristic)
- **Admissible heuristic**: `h(n) <= h*(n)` (never overestimates)
- A* with admissible h is optimal
- Terminate when goal is **dequeued**, not enqueued

### Lecture 5: Graph Search & Tree Search
- **Graph Search**: Track expanded states (closed set) - avoids redundancy
- **Consistency**: `h(A) - h(C) <= cost(A to C)` (triangle inequality)
- A* optimal in graph search requires **consistent** heuristic
- Consistency => Admissibility (not vice versa)
- **Heuristic dominance**: If h_a(n) >= h_c(n) for all n, h_a dominates
- `max(h_a, h_b)` is also admissible if both are

### Lecture 6: Local Search & Meta-Heuristics
- **Hill Climbing**: Move to best neighbor, gets stuck in local optima
- **Simulated Annealing**: Accept worse moves with probability `e^(deltaE/T)`
  - Temperature schedule controls exploration/exploitation
- **Beam Search**: Keep K best states, share information
- **Genetic Algorithms**: Population, fitness, selection, crossover, mutation
- **Gradient Descent** in continuous spaces (same as ML!)

---

## Key Formulas Quick Reference

### Linear Regression (ML)
```
y = X*beta
beta_hat = (X'X)^(-1) * X'y
H = X(X'X)^(-1)X'  (hat matrix)
RSS = sum((y - y_hat)^2)
R^2 = 1 - RSS/TSS

Ridge: beta = (X'X + lambda*I)^(-1) X'y
LASSO: minimize RSS + lambda*sum(|beta_j|)
```

### Gradient Descent (Both)
```
theta = theta - alpha * gradient(Loss)
For linear regression: gradient = -2 * X' * (y - X*beta)
```

### Search Algorithms (AI)
```
f(n) = g(n) + h(n)  (A* evaluation function)
g(n) = path cost from start to n
h(n) = heuristic estimate from n to goal

Admissibility: h(n) <= h*(n)
Consistency: h(A) <= cost(A,C) + h(C)
```

### Logistic Regression (ML)
```
P(y=1|x) = sigmoid(w'x) = 1/(1 + e^(-w'x))
log(P(y=1)/P(y=0)) = w'x
```

---

## Assignment 1 Specific Topics

Your ML homework covers:
1. **Hat Matrix Properties** (L2-L3) - symmetric, idempotent, eigenvalues, trace interpretation
2. **Linear Regression Capabilities** (L3) - which curves can be estimated
3. **Housing Price Prediction** (L2-L4) - one-hot encoding, matrix operations, scikit-learn
4. **Leverage & Influence** (L4) - hat matrix diagonal, residuals
5. **Regression Methods Comparison** (L3):
   - Successive Orthogonalization (Gram-Schmidt)
   - Lasso (feature selection)
   - Ridge (shrinkage)
   - Metrics: MSE, R^2, RSS

---

## Study Strategy

### For ML Homework:
1. Focus on matrix operations and hat matrix properties
2. Understand the connection between leverage (H diagonal) and influential points
3. Practice implementing regression in Python (numpy, scikit-learn)
4. Know when features are linearly dependent (multicollinearity)

### For AI Test:
1. Master search algorithms (DFS, BFS, UCS, A*)
2. Understand admissibility vs consistency for heuristics
3. Know agent types and PEAS framework
4. Local search methods and when each is appropriate

### Shared Concepts to Master:
1. **Gradient Descent** - understand it deeply (used in both)
2. **Optimization landscapes** - local vs global optima
3. **Tradeoffs** - exploration vs exploitation, bias vs variance

---

## Image Index

Images extracted from lectures are in `[course]/extracted/images/[lecture]/`

Key diagrams to review:
- ML: Bias-variance curves, double descent, correlation heatmaps
- AI: Search tree examples, A* contours, agent diagrams, hill climbing landscapes

---

## Lecture Recordings & Transcripts

### ML Course Video Transcripts
Full transcripts of lecture recordings are available in `ML/extracted/transcripts/`

| Video | Duration | Content Summary |
|-------|----------|-----------------|
| video01 | ~78 min | Course intro, syllabus, ML types, trends, when NOT to use ML |
| video02 | ~77 min | Linear regression intro, NYC taxi example, feature engineering, hat matrix |
| video03 | ~64 min | Gram-Schmidt, regularization (Ridge/LASSO), encoding categorical variables |
| video04 | ~78 min | Leverage vs influence, cross-validation, gradient descent, bias-variance, double descent |
| video05 | ~66 min | Model complexity philosophy, classification intro, logistic regression |

**Timestamps available**: Each transcript has a `_timestamps.txt` version for navigating to specific moments.

**Key topics covered in recordings but not fully in slides**:
- Detailed derivations with step-by-step explanations
- Student Q&A and clarifications
- Real-world examples and professor's research perspective
- Practical coding advice (Colab, Overleaf, LLM usage)
- GenAI policy details and rationale
