# Project Guidelines & Engineering Standards
 
## 🏛 Core Engineering Principles
 
All development must prioritize **managing complexity** and **optimizing for learning**. Adhere to these five attributes of high-quality software:
 
* **Modularity**: Divide the system into independent, replaceable components with clear boundaries. If you can't replace a part without rewriting others, it isn't modular.
* **Loose Coupling**: Minimize interdependencies between modules. Modules should communicate through stable interfaces, not internal implementation details.
* **High Cohesion**: Ensure every module has a single, well-defined purpose. "Put things that change together, together; keep things that change for different reasons apart."
* **Abstraction**: Use abstractions to hide "how" something works (implementation) and expose only "what" it does (intent). This reduces the cognitive load required to understand a system.
* **Encapsulation**: Protect the internal state of a module. No external component should ever reach into another's internals.
 
## 🧪 TDD & Spec-Driven Workflow
 
We follow a scientific, empirical approach: **Hypothesis (Test) -> Experiment (Code) -> Observe (Verify).**
 
1. **Spec First**: Update `specs/FEATURE_NAME.md` to define the "Success Criteria." Use this as the "Source of Truth."
2. **Plan Small**: Break work into batches of < 200 lines. Use a `PLAN.md` to track iterative progress.
3. **Red (Test)**: Write the smallest possible failing test. This defines the next requirement.
4. **Green (Implement)**: Write the minimal code to pass. Avoid "speculative generality" (don't build for future "maybe" needs).
5. **Refactor**: Improve design while keeping tests green. This is where you enforce **Modularity** and **Cohesion**.
 
## 🚀 Iterative Execution
* **Trunk-Based Focus**: Commit small, functional increments frequently to keep the "Main" branch deployable.
* **Fast Feedback**: Run the test suite (`npm test` or equivalent) after every code change. If feedback takes > 10 seconds, optimize the test suite.
* **Continuous Improvement**: If you find a bug, write a failing test first to prevent regression and prove your understanding of the failure.
 
## 🧠 Context Management
* Summarize the current state in `PLAN.md` every 30-60 minutes to prevent "Context Drift."
* If the AI starts making repetitive errors, refresh the session and point it back to this `CLAUDE.md` to realign with these engineering standards.