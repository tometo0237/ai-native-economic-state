# Economic State in AI-native Economic Loops

*An AI Judgment Perspective*

[Live Interactive Demo](https://tometo0237.github.io/ai-native-economic-state/demo/)

## 1. Overview

AI agents are increasingly capable of making judgments and initiating economically meaningful actions.

However, economic interactions are rarely isolated events. An action may change the existing economic state, and its confirmed outcome becomes the basis for subsequent judgments and interactions.

The ability to make an effective judgment at a particular moment does not necessarily establish the ability to sustain an economic interaction over time.

This introduces a fundamental question: how should Economic State be organized so that it can continuously support AI-native economic interactions?

This project explores Economic State as a foundational component of continuous AI-native Economic Loops, from the perspective of AI Judgment.

Decision Models provide a general mechanism for making judgments based on a given state and question. By situating this capability within continuous economic interactions, this project identifies Economic State as a specific object of research and design.

Economic State is not a new concept. However, emerging AI judgment capabilities open new possibilities for processing economic states that involve semantic information, contextual relationships, and conditions that may be difficult to capture entirely through predefined rules.

The intersection of AI Judgment and Economic Loops therefore creates a new design space: how Economic State can be represented, processed, reconstructed, and reused across successive economic interactions.

Rather than developing a complete economic execution infrastructure, the project initially focuses on two closely related dimensions:

- **State Representation** — how economic state is organized and expressed for AI judgment.
- **State Continuity** — whether economic state can remain coherent and usable across successive interactions.

## 2. General Problem

**How should Economic State be represented for AI-native Judgment, so that judgments can support economic actions and subsequent interactions?**

The central concern is not merely whether an AI model can interpret an economic state for a single judgment.

It is whether the state representation can support the ongoing process of economic interactions, including the incorporation of newly confirmed information and the continuity of state across successive interactions.

A minimal Economic Loop can be represented as:

`Economic State + Question → AI Judgment → Economic Action → Execution Confirmation → State Reconstruction → Updated Economic State`

The updated state becomes the input for subsequent interactions.

Within this process, Economic State serves as the connection between judgments, economic actions, and their consequences.

Economic State is therefore not merely an input to AI Judgment. It provides a means of carrying economically relevant conditions from previous interactions into subsequent judgments and actions.

While individual economic interactions can be processed independently, continuous Economic Loops require a mechanism through which the outcomes of previous interactions can inform subsequent ones. Economic State provides a foundation for this continuity.

A representation that is sufficient for an individual judgment may not necessarily provide a suitable foundation for continuous economic interactions.

This potential gap between single-judgment capability and State Continuity motivates the research.

## 3. Research Dimensions

### 3.1 State Representation

How should Economic State be organized and represented for AI Judgment?

The project explores two approaches.

**A — Natural Language-based State Representation**

Economic facts, historical records, current requests, and relevant constraints are expressed through natural language descriptions.

This approach offers flexibility and can support effective individual AI judgments.

However, when new economic information needs to be incorporated, the existing state representation may need to be reorganized or reconstructed.

Without explicit and stable representation conventions, this process may require additional interpretation and scenario-specific processing.

Whether such representations can maintain sufficient consistency and continuity across extended interactions remains an open question.

**B — Standardized Economic State Representation**

Economic information is organized through explicit, bounded, and reusable representation conventions.

Standardization here means more than converting natural language into JSON or simply introducing structured fields.

It explores whether economic information can be organized through relatively stable conventions that can be reused across judgments and subsequent interactions.

The potential value of standardization is not limited to making state easier for AI to interpret. It may also provide a more manageable foundation for maintaining and reconstructing state as economic interactions evolve.

### 3.2 State Continuity

How can Economic State remain coherent and usable across successive interactions?

State Continuity concerns whether an existing state can continue to provide a suitable basis for subsequent judgments as new information and economic outcomes emerge.

One important operation within this process is **State Reconstruction**:

How can an existing state and newly confirmed economic information be combined to produce an updated state for subsequent interactions?

Conceptually, this process can be expressed as:

`Existing Economic State + Newly Confirmed Information → State Reconstruction → Updated Economic State`

The representation of the existing state may directly affect how this process can be carried out.

For example, under predefined representation and reconstruction conventions, newly confirmed economic information could be incorporated into a structured state through deterministic code.

External information could be obtained through tool interfaces, such as MCP, or other execution-confirmation mechanisms.

This is one possible implementation approach, rather than a general solution to State Reconstruction.

The relationship between State Representation and State Continuity is therefore central to this research.

**Can standardization reduce not only the friction of interpreting Economic State, but also the friction of carrying it forward across successive interactions?**

## 4. Experimental Demonstration: Refund Interaction

A refund interaction serves as the initial experimental scenario for exploring the relationship between State Representation and State Continuity.

### 4.1 Experimental Setup

A customer has paid 20 USDC for a service that has not been delivered. The confirmed refund amount is initially zero.

The experiment explores two approaches to representing the economic state.

The experiment uses real API calls to the Sage Decision Model as the AI judgment component.

**A — Natural Language-based State Representation**

The initial economic facts and refund request are expressed through natural language and provided for AI judgment.

Following an affirmative judgment, the local simulator executes the refund and records an execution confirmation.

The A baseline stops after this initial interaction. The original natural-language state representation remains unchanged after execution confirmation, even though the confirmed economic facts have changed.

**B — Structured Economic State Representation**

The experiment uses a case-specific structured state to explore the proposed direction of Standardized Economic State Representation.

Economic information is organized through explicit fields in a structured state.

The interaction proceeds through three successive states.

**State 1 — Initial Economic State**

The customer has paid 20 USDC, the service is confirmed as not delivered, and no refund has been issued.

The first refund request, REFUND-001, is submitted.

AI Judgment returns an affirmative result.

Following local simulated execution and confirmation, the newly confirmed refund information is incorporated into the existing state.

**State 2 — Reconstructed Economic State**

A deterministic reconstruction process incorporates the confirmed refund outcome into the existing structured state.

The confirmed refund amount changes from 0 to 20 USDC.

This intermediate state is produced through State Reconstruction. No additional AI judgment is performed at this stage.

**State 3 — Subsequent Economic Interaction**

The customer submits another refund request, REFUND-002, for the same order.

The existing confirmed economic facts are preserved, while the new request is incorporated into the state.

AI Judgment returns a negative result. The second refund is not executed.

The three states represent the progression of the same economic interaction:

`State 1 → State 2 → State 3`

The experiment focuses on how different state representations support the incorporation of newly confirmed economic information and subsequent AI judgments.

### 4.2 Experimental Results

The new experimental batch completed three fresh API calls.

All three calls returned HTTP 200, with the model identified as `levanto-sage-2`.

| Representation | Judgment Input | Result | P(Yes) |
|---|---|---|---:|
| A — Natural Language | Initial refund request | Yes | 0.999755 |
| B — Structured State | State 1 · REFUND-001 | Yes | 0.999381 |
| B — Structured State | State 3 · REFUND-002 | No | 0.004431 |

The resulting economic paths were:

**A — Natural Language-based State Representation**

- Initial refund approved.
- Local simulated execution confirmed.
- Confirmed refund amount: 20 USDC.
- Original state representation remains unchanged after execution confirmation.

**B — Structured Economic State Representation**

- State 1: Confirmed refund amount = 0 USDC.
- First judgment: Yes.
- Local simulated execution confirmed.
- Deterministic State Reconstruction produces State 2.
- State 2: Confirmed refund amount = 20 USDC.
- A subsequent request produces State 3.
- Second judgment: No.
- No second refund executed.
- Confirmed refund amount remains 20 USDC.

The experiment illustrates two different aspects of the research problem.

First, A demonstrates that a natural-language-based state representation can support an initial AI judgment and economic action. However, after the action is confirmed, the original representation does not automatically incorporate the newly established economic fact.

Second, B demonstrates a candidate approach in which newly confirmed information can be incorporated into an explicitly structured state through deterministic reconstruction, allowing the resulting state to serve as the basis for a subsequent judgment.

The experiment provides an initial demonstration of how representation conventions may affect the manageability of State Reconstruction and subsequent interactions.

The A and B paths are intentionally asymmetric: A establishes an initial judgment baseline, while B extends the interaction to demonstrate State Reconstruction and subsequent judgment.

The experiment does not establish that natural language-based representations cannot support continuous interactions, nor that structured representations are inherently more reliable or effective.

The current experiment uses a single refund scenario and does not establish the general superiority or reusability of either approach.

### 4.3 Implementation and Scope

The current prototype integrates:

- Natural language-based and case-specific structured economic state representations.
- Real AI judgment API calls.
- A local simulated economic execution layer.
- Execution confirmation.
- Deterministic State Reconstruction for the structured representation.
- Successive Economic State records and judgment inputs.

The B reconstruction mechanism currently uses predefined, case-specific logic to incorporate confirmed execution information into the structured state.

The current implementation of B is a case-specific structured representation, rather than an established or universally applicable Economic State Standard.

The economic execution and confirmation are simulated locally. The experiment does not involve real payments, settlement, or live MCP-based external confirmation.

The prototype is intended to make the research problem observable and provide a basis for further exploration, rather than to deliver a complete economic execution infrastructure or a finalized State Reconstruction solution.

## 5. Broader Research Perspective

More broadly, this project seeks to establish Economic State as an explicit object of research at the intersection of AI Judgment and continuous economic interactions. This intersection opens a new research and design space centered on Economic State as a foundational component of AI-native Economic Loops.

From the perspective of AI Judgment, Economic State Representation and Economic State Continuity serve as initial entry points into this broader research space. The refund experiment represents an initial exploration of these dimensions, while the broader research space extends beyond any particular economic scenario or implementation approach.

## 6. Running the Prototype

The project includes an offline demonstration viewer and archived experimental records.

Open `demo/index.html` in a browser to explore the demonstration.

The archived demonstration does not require an API key, server, or network connection.

For new experimental runs, Python 3.10+ and access to the judgment API are required. Configure the API credentials using the project's environment template.


Set SAGE_API_KEY in the process environment before running a new experiment. The empty .env.example is a template; .env files are not loaded automatically. From the project root, run python experiment/run_demo.py. This makes live API requests, creates a new results batch, and updates demo/data/batch.js. For offline replay, open demo/index.html or Economic-State-Replay.html directly.
