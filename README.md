<div align="center">

# 🛍️ SHOPCIRCLE

### DISCOVER · COMPARE · SHOP TOGETHER

**An AI-powered conversational smartphone shopping assistant**

<br/>

<img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" />
<img src="https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" />
<img src="https://img.shields.io/badge/Ollama-000000?style=for-the-badge&logo=ollama&logoColor=white" />
<img src="https://img.shields.io/badge/Llama_3.2-7B61FF?style=for-the-badge" />
<img src="https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white" />

<br/><br/>

**Website:** ShopCircle  
**AI Shopping Assistant:** Shoppie  
**Repository:** [github.com/zmuskan/shopcircle](https://github.com/zmuskan/shopcircle)

</div>

---

# 📑 Table of Contents

1. [Project Overview](#1-project-overview)
2. [Problem Statement](#2-problem-statement)
3. [Product Vision and Objectives](#3-product-vision-and-objectives)
4. [Solution Overview](#4-solution-overview)
5. [Core Features](#5-core-features)
6. [System Architecture](#6-system-architecture)
7. [End-to-End Application Flow](#7-end-to-end-application-flow)
8. [Technical Design and Implementation](#8-technical-design-and-implementation)
9. [Natural-Language Query Interpretation](#9-natural-language-query-interpretation)
10. [Conversational Context Management](#10-conversational-context-management)
11. [Recommendation Engine](#11-recommendation-engine)
12. [Filtering and Ranking Methodology](#12-filtering-and-ranking-methodology)
13. [Recommendation Explanations](#13-recommendation-explanations)
14. [Why Structured Filtering Instead of RAG?](#14-why-structured-filtering-instead-of-rag)
15. [Shopping Experience and User Journey](#15-shopping-experience-and-user-journey)
16. [Cart and Checkout Workflow](#16-cart-and-checkout-workflow)
17. [Data Handling and Reliability](#17-data-handling-and-reliability)
18. [Technology Stack](#18-technology-stack)
19. [Project Structure](#19-project-structure)
20. [Testing and Evaluation](#20-testing-and-evaluation)
21. [Engineering Decisions and Trade-offs](#21-engineering-decisions-and-trade-offs)
22. [Performance and Concurrency Considerations](#22-performance-and-concurrency-considerations)
23. [Security, Privacy and Cost Considerations](#23-security-privacy-and-cost-considerations)
24. [Limitations](#24-limitations)
25. [Future Improvements](#25-future-improvements)
26. [Installation and Setup](#26-installation-and-setup)
27. [Running the Application](#27-running-the-application)
28. [Running Tests](#28-running-tests)
29. [Demonstration Walkthrough](#29-demonstration-walkthrough)
30. [AI-Assisted Development Disclosure](#30-ai-assisted-development-disclosure)
31. [Challenge Submission Notes](#31-challenge-submission-notes)
32. [Author](#32-author)

---

# 1. Project Overview

**ShopCircle** is a conversational shopping assistant that simplifies smartphone discovery, comparison and purchase decision-making.

The application combines a local language model with a deterministic product recommendation engine to translate natural-language shopping requests into structured product requirements.

Instead of manually navigating multiple filters, users can describe what they want in ordinary language.

For example:

> I need a 5G smartphone under ₹25,000 with at least 8GB RAM, 128GB storage and good battery life.

ShopCircle's AI assistant, **Shoppie**, interprets the request, extracts mandatory constraints and preferences, and passes the structured requirements to the recommendation engine.

The engine filters the catalogue, ranks eligible products and presents recommendations with explanations grounded in available product information.

Users can refine their search conversationally, browse the catalogue, compare smartphones, add products to a cart, adjust quantities and review a checkout preview.

## Product positioning

ShopCircle is designed around the idea of making shopping more conversational and less fragmented.

Its social-shopping positioning is reflected in the product identity and experience. It is an independent prototype, not an official MySocially integration.

### Product identity

| Element | Description |
|---|---|
| Product | ShopCircle |
| AI assistant | Shoppie |
| Domain | Smartphone shopping |
| Primary interaction | Conversational product discovery |
| Recommendation approach | AI interpretation + deterministic filtering and ranking |
| Interface | Streamlit |
| Language model | Llama 3.2 through Ollama |

---

# 2. Problem Statement

Online shopping provides access to large product catalogues, but finding the right product can still require substantial manual effort.

A customer evaluating smartphones may need to consider:

- Price and affordability
- RAM and internal storage
- Battery capacity
- Camera specifications
- Processor performance
- Display characteristics
- Connectivity requirements
- NFC availability
- Device weight
- Water resistance
- Product availability

Traditional filter-based interfaces require users to select these conditions individually.

The problem becomes more complicated when users express requirements in natural language or modify them during a search.

For example:

1. A user initially requests a smartphone under ₹25,000.
2. They add an 8GB RAM requirement.
3. They then request NFC.
4. They decide to remove the budget restriction.
5. They prioritise battery life.

A basic search interface may require the user to restart the process or manually reconstruct the filters.

A conversational shopping assistant should instead understand the intent behind each request and update the existing search state appropriately.

## Core problem

**How can a shopping application convert flexible natural-language requirements into reliable product recommendations without allowing language-model output to compromise mandatory product constraints?**

This is the central engineering problem addressed by ShopCircle.

---

# 3. Product Vision and Objectives

The objective is to build a working prototype that demonstrates a complete product-discovery workflow rather than a chatbot that merely discusses products.

The project focuses on five objectives.

| Objective | Intended outcome |
|---|---|
| Conversational discovery | Allow users to describe requirements naturally |
| Reliable recommendations | Enforce mandatory constraints programmatically |
| Preference relevance | Rank eligible products according to user priorities |
| Shopping interaction | Support browsing, comparison and cart operations |
| Engineering reliability | Test query interpretation and recommendation behaviour |

## Design principles

**1. Natural interaction**

Users should not need to understand database fields or technical product attributes before searching.

**2. Deterministic correctness**

Mandatory product requirements must be enforced by application logic, not left entirely to an LLM.

**3. Explainability**

Recommendations should have understandable reasons connected to catalogue attributes.

**4. Context preservation**

A follow-up should modify the existing request rather than unnecessarily discarding previous constraints.

**5. Graceful failure**

An unavailable or unreliable LLM should not automatically make the entire application unusable.

**6. Honest shopping workflow**

A checkout preview must not be represented as a real transaction or payment integration.

---

# 4. Solution Overview

ShopCircle uses a hybrid architecture:

- An LLM interprets natural-language shopping requests.
- A validation layer checks the interpreted requirements.
- A context-management layer handles conversational refinement.
- A deterministic recommendation engine applies mandatory filters.
- A ranking component prioritises suitable products.
- An explanation component produces catalogue-grounded recommendation reasons.
- Streamlit presents the results and shopping interactions.

The LLM is responsible for interpreting language.

Python is responsible for enforcing product-selection rules.

This separation is fundamental to the system design.

## High-level workflow

```mermaid
flowchart TD
    A(["👤 Customer"]) --> B["💬 Natural-language request"]
    B --> C["🧠 Shoppie: AI interpretation"]
    C --> D["📋 Structured requirements"]
    D --> E["🔍 Validation and context handling"]
    E --> F["⚙️ Recommendation engine"]
    F --> G["✅ Mandatory constraint filtering"]
    G --> H["⭐ Preference-based ranking"]
    H --> I["📱 Recommended products"]
    I --> J["⚖️ Compare products"]
    I --> K["🛒 Add to cart"]
    K --> L["💳 Checkout preview"]

    style A fill:#EADFFF,stroke:#805AD5,color:#35205B
    style B fill:#E1ECFF,stroke:#3973C6,color:#173B70
    style C fill:#DDF7EE,stroke:#279B79,color:#145B48
    style D fill:#FFF1D9,stroke:#D99A36,color:#704A13
    style E fill:#FCE1F1,stroke:#C45D99,color:#713354
    style F fill:#E5E7FF,stroke:#7377CE,color:#30336F
    style G fill:#FFE2E2,stroke:#D65B5B,color:#752929
    style H fill:#FFF4CC,stroke:#D6A62B,color:#70520A
    style I fill:#DDF4DF,stroke:#4B9B58,color:#24572C
    style J fill:#E1ECFF,stroke:#3973C6,color:#173B70
    style K fill:#FCE1F1,stroke:#C45D99,color:#713354
    style L fill:#DDF4DF,stroke:#4B9B58,color:#24572C
```

---

# 5. Core Features

## 5.1 Conversational smartphone discovery

Users can search using natural-language instructions.

Example:

> Find a smartphone below ₹30,000 with 8GB RAM, 256GB storage and 5G.

The query interpreter extracts the relevant requirements and passes them to the recommendation engine.

## 5.2 Follow-up search refinement

Users can modify an existing search.

Examples:

- "Only show phones with NFC."
- "Remove the budget restriction."
- "Prioritise battery life."
- "Show cheaper alternatives."
- "Show all matching phones."

The application attempts to preserve relevant existing constraints while applying the new instruction.

## 5.3 Mandatory product filtering

Supported product requirements include:

| Attribute | Filtering behaviour |
|---|---|
| Price | Maximum budget |
| RAM | Minimum RAM requirement |
| Storage | Minimum storage requirement |
| 5G | Required connectivity |
| NFC | Required feature |
| Weight | Maximum weight |
| Water resistance | Required capability |
| Stock | In-stock availability |

The filtering stage excludes products that fail mandatory requirements.

## 5.4 Preference-based recommendations

Users can express preferences such as:

- Good battery life
- Better camera
- Strong performance
- Better display
- Lightweight design
- Affordable alternatives

These preferences influence ranking after mandatory filtering.

## 5.5 Product catalogue browsing

Users can browse products without entering a conversational query.

The interface supports product cards, pagination and availability indicators.

## 5.6 Stock visibility

Product availability is presented clearly.

In-stock and out-of-stock products are visually distinguished.

Out-of-stock products should not be mistaken for currently available purchasing options.

## 5.7 Product comparison

Users can compare up to three smartphones.

The comparison interface presents relevant specifications side by side to support decision-making.

## 5.8 Shopping cart

Users can:

- Add products to the cart.
- Adjust quantities.
- Remove products.
- Review selected items.
- View the calculated subtotal.

## 5.9 Buy Now and checkout preview

The prototype supports a Buy Now interaction and checkout preview.

The checkout experience is demonstrative only.

There is no live payment processing, merchant order creation or actual purchase.

---

# 6. System Architecture

The architecture separates user interaction, language interpretation, recommendation logic and catalogue access.

```mermaid
flowchart TB
    USER(["👤 User"])

    subgraph PRESENTATION["🎨 Presentation Layer"]
        APP["app.py"]
        UI["Streamlit UI"]
        CART["Cart and comparison"]
    end

    subgraph INTELLIGENCE["🧠 Query Intelligence Layer"]
        INTERPRETER["AI Query Interpreter"]
        OLLAMA["Ollama"]
        MODEL["Llama 3.2"]
        VALIDATION["Output validation"]
        CONTEXT["Conversation context"]
        FALLBACK["Deterministic query parser"]
    end

    subgraph RECOMMENDATION["⚙️ Recommendation Layer"]
        ENGINE["Recommendation Engine"]
        FILTER["Hard constraint filtering"]
        RANK["Preference ranking"]
        SELECT["Product selection"]
        EXPLAIN["Explanation generation"]
    end

    subgraph DATA["📦 Data Layer"]
        LOADER["Data loader"]
        CATALOGUE[("Smartphone catalogue")]
    end

    USER --> APP
    APP --> UI
    UI --> INTERPRETER
    UI --> CART

    INTERPRETER --> OLLAMA
    OLLAMA --> MODEL
    MODEL --> VALIDATION
    VALIDATION --> CONTEXT
    INTERPRETER -. "Fallback" .-> FALLBACK

    CONTEXT --> ENGINE
    FALLBACK --> ENGINE

    ENGINE --> FILTER
    FILTER --> RANK
    RANK --> SELECT
    SELECT --> EXPLAIN

    LOADER --> CATALOGUE
    CATALOGUE --> ENGINE

    EXPLAIN --> UI
    UI --> USER

    style PRESENTATION fill:#F1EAFE,stroke:#805AD5,color:#35205B
    style INTELLIGENCE fill:#E7F2FF,stroke:#3973C6,color:#173B70
    style RECOMMENDATION fill:#E5F7EF,stroke:#279B79,color:#145B48
    style DATA fill:#FFF3DF,stroke:#D99A36,color:#704A13
```

## Architectural responsibilities

| Component | Responsibility |
|---|---|
| Presentation layer | User interaction and visual rendering |
| Query interpreter | Natural-language understanding |
| Ollama | Local model execution |
| Llama 3.2 | Request interpretation |
| Validation | Check model output before use |
| Context management | Preserve and update search requirements |
| Fallback parser | Interpret supported queries without successful LLM inference |
| Recommendation engine | Coordinate product selection |
| Filtering | Enforce mandatory requirements |
| Ranking | Prioritise eligible products |
| Explanation generation | Produce catalogue-grounded reasons |
| Data loader | Read and prepare catalogue data |

---

# 7. End-to-End Application Flow

A typical recommendation request follows this sequence.

```mermaid
sequenceDiagram
    actor User
    participant UI as Streamlit UI
    participant AI as Query Interpreter
    participant LLM as Ollama / Llama 3.2
    participant Engine as Recommendation Engine
    participant Data as Product Catalogue

    User->>UI: Enter shopping request
    UI->>AI: Submit natural-language query
    AI->>LLM: Request structured interpretation
    LLM-->>AI: Structured requirements
    AI->>AI: Validate and merge context
    AI->>Engine: Pass search constraints
    Engine->>Data: Access catalogue records
    Data-->>Engine: Product data
    Engine->>Engine: Apply hard filters
    Engine->>Engine: Rank eligible products
    Engine->>Engine: Generate explanations
    Engine-->>UI: Ranked recommendations
    UI-->>User: Display product cards
```

## Failure and fallback flow

```mermaid
flowchart TD
    A["User submits query"] --> B["Attempt LLM interpretation"]
    B --> C{"Valid structured output?"}

    C -->|Yes| D["Validate requirements"]
    C -->|No| E["Use deterministic fallback parser"]

    D --> F["Recommendation engine"]
    E --> F

    F --> G["Apply hard filters"]
    G --> H["Rank eligible products"]
    H --> I["Display results"]

    style A fill:#EADFFF,stroke:#805AD5,color:#35205B
    style B fill:#DDEBFF,stroke:#3973C6,color:#173B70
    style C fill:#FFF1D9,stroke:#D99A36,color:#704A13
    style D fill:#DDF7EE,stroke:#279B79,color:#145B48
    style E fill:#FFE2E2,stroke:#D65B5B,color:#752929
    style F fill:#E5E7FF,stroke:#7377CE,color:#30336F
    style G fill:#FFF4CC,stroke:#D6A62B,color:#70520A
    style H fill:#FCE1F1,stroke:#C45D99,color:#713354
    style I fill:#DDF4DF,stroke:#4B9B58,color:#24572C
```

The fallback parser is not intended to replace the language model's full natural-language capability. It provides a deterministic alternative for supported query patterns.

---

# 8. Technical Design and Implementation

The application is organised into Python modules with distinct responsibilities.

## 8.1 Application entry point

`app.py`

Responsibilities:

- Initialise the Streamlit application.
- Load the relevant application components.
- Coordinate the user interface and recommendation workflow.
- Manage application-level interactions.

## 8.2 AI query interpreter

`src/ai_query_interpreter.py`

Responsibilities:

- Communicate with the local Ollama model.
- Interpret natural-language shopping requests.
- Extract structured product requirements.
- Handle conversational search instructions.
- Return interpreted requirements for downstream validation.

## 8.3 Deterministic query parser

`src/query_parser.py`

Responsibilities:

- Recognise supported query patterns.
- Extract common shopping constraints.
- Provide a fallback when AI interpretation is unsuccessful.
- Reduce dependence on successful LLM inference for supported patterns.

## 8.4 Data loader

`src/data_loader.py`

Responsibilities:

- Load the smartphone catalogue.
- Prepare catalogue data for recommendation processing.
- Support consistent downstream access to product attributes.

## 8.5 Recommendation engine

`src/recommendation_engine.py`

Responsibilities:

- Coordinate recommendation processing.
- Apply mandatory constraints.
- Integrate ranking behaviour.
- Return eligible recommendations.

## 8.6 Ranking module

`src/ranking.py`

Responsibilities:

- Prioritise eligible products.
- Apply preference-oriented ranking.
- Support affordability and product-attribute priorities.

## 8.7 Explanation module

`src/explanations.py`

Responsibilities:

- Generate recommendation explanations.
- Connect recommendation reasons to catalogue attributes.
- Avoid presenting unsupported specifications as product facts.

## 8.8 User interface

`src/ui.py`

Responsibilities:

- Render catalogue and recommendation cards.
- Display product specifications.
- Support pagination and availability indicators.
- Present comparison and shopping interactions.
- Support cart and checkout-preview workflows.

---

# 9. Natural-Language Query Interpretation

Natural-language interpretation is the first intelligence component in the recommendation pipeline.

The purpose is to translate an informal shopping request into structured requirements that the Python recommendation engine can process.

## Example

**User input:**

> I need a phone under ₹25,000 with 8GB RAM, 128GB storage, 5G and good battery life.

The interpreter should identify:

| Field | Requirement | Type |
|---|---|---|
| Budget | ₹25,000 maximum | Hard constraint |
| RAM | Minimum 8GB | Hard constraint |
| Storage | Minimum 128GB | Hard constraint |
| Connectivity | 5G required | Hard constraint |
| Battery | High priority | Soft preference |

## Interpretation pipeline

```mermaid
flowchart TD
    A["Natural-language input"] --> B["Prompt construction"]
    B --> C["Llama 3.2 inference"]
    C --> D["Structured response"]
    D --> E["Parse response"]
    E --> F{"Valid output?"}
    F -->|Yes| G["Normalise requirements"]
    F -->|No| H["Fallback parser"]
    G --> I["Recommendation-ready query"]
    H --> I

    style A fill:#EADFFF,stroke:#805AD5,color:#35205B
    style B fill:#DDEBFF,stroke:#3973C6,color:#173B70
    style C fill:#DDF7EE,stroke:#279B79,color:#145B48
    style D fill:#FFF1D9,stroke:#D99A36,color:#704A13
    style E fill:#FCE1F1,stroke:#C45D99,color:#713354
    style F fill:#FFF4CC,stroke:#D6A62B,color:#70520A
    style G fill:#DDF4DF,stroke:#4B9B58,color:#24572C
    style H fill:#FFE2E2,stroke:#D65B5B,color:#752929
    style I fill:#E5E7FF,stroke:#7377CE,color:#30336F
```

## Why structured interpretation matters

A language model is good at interpreting flexible language, but it should not independently decide which products are eligible.

For example, the phrase:

> At least 8GB RAM and 128GB storage.

Contains two distinct constraints.

The application must not confuse RAM with internal storage.

Structured interpretation makes these requirements explicit before product filtering begins.

---

# 10. Conversational Context Management

A shopping conversation is not necessarily a collection of independent searches.

Users often modify an existing request.

For example:

**Turn 1**

> Find a 5G phone under ₹25,000 with 8GB RAM.

**Turn 2**

> It should also have NFC.

**Turn 3**

> Remove the budget restriction.

The expected behaviour is:

| Requirement | After turn 1 | After turn 2 | After turn 3 |
|---|---|---|---|
| 5G | Required | Required | Required |
| RAM | 8GB minimum | 8GB minimum | 8GB minimum |
| NFC | Not specified | Required | Required |
| Budget | ₹25,000 | ₹25,000 | Removed |

This demonstrates why context handling must distinguish between:

- Adding a requirement
- Modifying a requirement
- Removing a requirement
- Starting a new search

## Context-management principle

A follow-up should modify only the relevant part of the existing search state.

An independent request should not unintentionally inherit unrelated constraints from an earlier search.

This is particularly important when interpreting short instructions such as:

- "Remove that."
- "Add NFC."
- "Make it cheaper."
- "Show all."
- "Start again."

The interpreter and application logic work together to produce the updated search requirements.

---

# 11. Recommendation Engine

The recommendation engine is responsible for converting structured requirements into a ranked product list.

It uses a two-stage approach:

1. Mandatory constraint filtering.
2. Preference-based ranking.

This separation is intentional.

A recommendation system should not allow a strong preference score to compensate for failure to satisfy an essential requirement.

## Recommendation pipeline

```mermaid
flowchart TD
    A["Structured user requirements"] --> B["Catalogue records"]
    B --> C["Data and attribute handling"]
    C --> D["Hard constraint filtering"]
    D --> E["Eligible product set"]
    E --> F["Preference-based ranking"]
    F --> G["Recommendation selection"]
    G --> H["Explanation generation"]
    H --> I["Ranked product results"]

    style A fill:#EADFFF,stroke:#805AD5,color:#35205B
    style B fill:#E1ECFF,stroke:#3973C6,color:#173B70
    style C fill:#E0F7F1,stroke:#279B79,color:#145B48
    style D fill:#FFE2E2,stroke:#D65B5B,color:#752929
    style E fill:#DDF4DF,stroke:#4B9B58,color:#24572C
    style F fill:#FFF4CC,stroke:#D6A62B,color:#70520A
    style G fill:#E5E7FF,stroke:#7377CE,color:#30336F
    style H fill:#FCE1F1,stroke:#C45D99,color:#713354
    style I fill:#DDF4DF,stroke:#4B9B58,color:#24572C
```

---

# 12. Filtering and Ranking Methodology

## 12.1 Hard constraints

Hard constraints are non-negotiable conditions.

Examples:

- Maximum budget
- Minimum RAM
- Minimum storage
- Required 5G connectivity
- Required NFC support
- Maximum weight
- Required water resistance
- Stock availability

A product that violates a mandatory condition should not enter the eligible recommendation set.

### Mathematical representation

Let:

- \(P\) represent the complete product catalogue.
- \(p\) represent an individual product.
- \(C_i(p)\) represent the \(i\)-th mandatory constraint.

The eligible product set is:

\[
P_{\text{eligible}} =
\{p \in P \mid C_i(p)=1 \;\; \forall i\}
\]

In other words, a product is eligible only when it satisfies every applicable mandatory constraint.

For a maximum-budget requirement:

\[
C_{\text{budget}}(p)=
\begin{cases}
1 & \text{if price}(p)\leq B\\
0 & \text{otherwise}
\end{cases}
\]

For a minimum RAM requirement:

\[
C_{\text{RAM}}(p)=
\begin{cases}
1 & \text{if RAM}(p)\geq R_{\min}\\
0 & \text{otherwise}
\end{cases}
\]

The actual filtering implementation applies the supported catalogue attributes and handles missing or unknown values conservatively.

## 12.2 Soft preferences

Soft preferences describe what the user would like, rather than what is absolutely required.

Examples:

- Better battery life
- Better camera
- Stronger performance
- Better display
- Lower weight
- Greater affordability

These preferences influence ranking after hard filtering.

## 12.3 Ranking theory

A general preference-ranking model can be represented as:

\[
S(p)=\sum_{j=1}^{n} w_j f_j(p)
\]

Where:

- \(S(p)\) is the preference score for product \(p\).
- \(w_j\) is the importance assigned to preference \(j\).
- \(f_j(p)\) represents the product's relative suitability for that preference.
- \(n\) is the number of considered preferences.

This equation describes the general ranking concept. It should not be interpreted as a claim that every attribute is converted into a calibrated numerical score in the current implementation.

The implemented ranking logic prioritises eligible products using the supported ranking rules and user preferences.

## 12.4 Why filtering comes first

Consider three hypothetical products:

| Product | Price | RAM | Battery |
|---|---:|---:|---|
| Phone A | ₹22,000 | 8GB | Good |
| Phone B | ₹28,000 | 12GB | Excellent |
| Phone C | ₹24,000 | 8GB | Very good |

User requirements:

- Budget: ₹25,000 maximum
- RAM: At least 8GB
- Preference: Best battery

Phone B may have the strongest battery, but it violates the mandatory budget.

It must therefore be excluded.

The eligible products are Phone A and Phone C.

The preference-ranking stage then determines which eligible product better matches the battery preference.

**The core principle: eligibility first, preference second.**

## 12.5 Missing and unknown values

Missing catalogue values require careful treatment.

For example, if storage capacity is unknown, the system should not assume that the product satisfies a minimum-storage requirement.

This avoids false-positive recommendations.

The same principle applies to other mandatory specifications.

---

# 13. Recommendation Explanations

A recommendation is more useful when the user understands why the product appeared.

ShopCircle provides explanations based on available catalogue information.

Examples of useful explanation categories:

- Meets the requested budget.
- Satisfies the minimum RAM requirement.
- Supports the requested connectivity.
- Matches the preferred battery characteristic.
- Is available in stock.

## Grounding principle

The explanation layer should use product attributes rather than inventing specifications.

If the catalogue does not contain a specification, the system should not present that specification as a verified fact.

This helps separate:

- Catalogue-supported product facts.
- User preferences.
- Recommendation reasoning.
- Information that is unavailable.

---

# 14. Why Structured Filtering Instead of RAG?

One of the important architectural decisions in ShopCircle is the decision not to introduce a vector database or a retrieval-augmented generation pipeline for the current catalogue.

## 14.1 Understanding the data

The smartphone catalogue is primarily structured data.

It contains attributes such as:

- Product name
- Price
- RAM
- Storage
- Battery
- Camera
- Connectivity
- Availability

These attributes can be queried directly.

A request such as:

> Show phones below ₹25,000 with at least 8GB RAM and 5G.

Can be represented as a structured filtering operation.

## 14.2 Where RAG is useful

Retrieval-augmented generation is useful when an application needs to retrieve relevant information from unstructured sources such as:

- Product manuals
- Long-form descriptions
- Technical documentation
- Reviews
- Policy documents
- Frequently asked questions

In those situations, semantic retrieval can help identify relevant passages.

## 14.3 Why it was not necessary here

For the current use case, introducing embeddings and a vector database would add:

- Embedding generation
- Vector storage
- Similarity retrieval
- Retrieval configuration
- Additional infrastructure
- More failure points

It would not replace the need for exact numerical filtering.

For example, semantic similarity alone is not a reliable mechanism for enforcing a strict maximum price.

## 14.4 Chosen approach

| Requirement | Chosen method |
|---|---|
| Understand natural language | LLM |
| Extract structured requirements | Query interpreter |
| Enforce price limits | Deterministic filtering |
| Enforce RAM and storage | Deterministic filtering |
| Check required features | Deterministic filtering |
| Prioritise preferences | Ranking logic |
| Explain recommendations | Catalogue-grounded explanations |

**Engineering decision:** Use the LLM where language understanding is valuable and deterministic Python logic where correctness and exact constraints matter.

RAG could become relevant if the product scope expands to include unstructured product documentation, reviews or large collections of descriptive content.

---

# 15. Shopping Experience and User Journey

ShopCircle is designed as more than a conversational search box.

The application supports a sequence of shopping activities.

```mermaid
flowchart TD
    A(["🏠 Open ShopCircle"]) --> B["Browse smartphone catalogue"]
    B --> C["Ask Shoppie for recommendations"]
    C --> D["Review ranked products"]
    D --> E{"Need refinement?"}

    E -->|Yes| F["Modify search conversationally"]
    F --> C

    E -->|No| G{"Next action"}

    G -->|Compare| H["Compare up to 3 products"]
    G -->|Add to cart| I["Shopping cart"]
    G -->|Buy now| J["Checkout preview"]

    H --> I
    I --> K["Adjust quantities or remove items"]
    K --> J

    J --> L(["Review prototype checkout"])

    style A fill:#EADFFF,stroke:#805AD5,color:#35205B
    style B fill:#E1ECFF,stroke:#3973C6,color:#173B70
    style C fill:#DDF7EE,stroke:#279B79,color:#145B48
    style D fill:#FFF4CC,stroke:#D6A62B,color:#70520A
    style E fill:#FFF1D9,stroke:#D99A36,color:#704A13
    style F fill:#FCE1F1,stroke:#C45D99,color:#713354
    style G fill:#E5E7FF,stroke:#7377CE,color:#30336F
    style H fill:#E1ECFF,stroke:#3973C6,color:#173B70
    style I fill:#DDF4DF,stroke:#4B9B58,color:#24572C
    style J fill:#FCE1F1,stroke:#C45D99,color:#713354
    style K fill:#FFF4CC,stroke:#D6A62B,color:#70520A
    style L fill:#DDF4DF,stroke:#4B9B58,color:#24572C
```

## User journey stages

| Stage | User action | Application response |
|---|---|---|
| Discovery | Opens catalogue | Displays available products |
| Search | Describes requirements | Interprets query |
| Recommendation | Reviews results | Shows matching products |
| Refinement | Adds or removes conditions | Updates search |
| Comparison | Selects products | Displays comparison |
| Cart | Adds products | Updates cart |
| Checkout | Reviews order | Shows checkout preview |

---

# 16. Cart and Checkout Workflow

The shopping workflow includes cart management and a checkout preview.

## Cart operations

- Add a product.
- Increase or decrease quantity.
- Remove a product.
- Review selected products.
- Calculate subtotal.

## Subtotal calculation

For products in a cart:

\[
\text{Subtotal}=\sum_{i=1}^{n}(q_i \times p_i)
\]

Where:

- \(q_i\) represents the quantity of product \(i\).
- \(p_i\) represents the catalogue price of product \(i\).
- \(n\) represents the number of cart line items.

## Checkout preview

The checkout preview provides a final review of the selected items and calculated subtotal.

It is a prototype interaction, not a production payment workflow.

### Explicit scope boundary

The current implementation does not claim to provide:

- Real payment processing
- Payment gateway integration
- Merchant order creation
- Live inventory reservation
- Shipment tracking
- Actual purchase confirmation

This distinction is important because a functional checkout preview is not equivalent to a production e-commerce transaction.

---

# 17. Data Handling and Reliability

The recommendation system depends on the quality and consistency of the product catalogue.

## Catalogue processing

The data-loading component prepares the spreadsheet data for downstream application logic.

The recommendation engine relies on product attributes to evaluate user requirements.

## Data-quality considerations

Important considerations include:

1. Missing values.
2. Numeric fields represented in inconsistent formats.
3. Different representations of boolean attributes.
4. Unknown product specifications.
5. Product availability.
6. Price and specification consistency.

## Reliability principle

The system should not silently treat missing information as proof that a product satisfies a mandatory requirement.

For example:

If a product's storage capacity is unavailable, it should not automatically pass a minimum-storage constraint.

This is a conservative recommendation strategy intended to reduce incorrect matches.

---

# 18. Technology Stack

| Technology | Role |
|---|---|
| Python | Application logic |
| Streamlit | Interactive web application |
| Pandas | Data processing |
| Ollama | Local LLM runtime |
| Llama 3.2 | Natural-language query interpretation |
| Requests | HTTP communication |
| OpenPyXL | Excel workbook handling |
| Pytest | Automated testing |
| Pytest-Cov | Test coverage measurement |

## Why this stack?

### Python

Provides the core application logic and integrates the data-processing and AI components.

### Streamlit

Enables rapid development of an interactive application without requiring a separate frontend framework and backend API architecture.

### Pandas

Provides convenient processing of structured catalogue records.

### Ollama

Allows the language model to run locally.

### Llama 3.2

Interprets conversational shopping requirements.

### Pytest

Provides repeatable automated tests for the interpreter and recommendation engine.

---

# 19. Project Structure

```text
shopcircle/
│
├── app.py
│
├── src/
│   ├── __init__.py
│   ├── ai_query_interpreter.py
│   ├── data_loader.py
│   ├── explanations.py
│   ├── query_parser.py
│   ├── ranking.py
│   ├── recommendation_engine.py
│   └── ui.py
│
├── tests/
│   ├── test_ai_interpreter.py
│   └── test_recommendation_engine.py
│
├── data/
│   └── catalogue.xlsx
│
├── requirements.txt
├── .gitignore
└── README.md
```

**Data note:** The catalogue workbook is local assignment-provided data and is intentionally excluded from Git version control. It must be obtained separately through the authorised source.

---

# 20. Testing and Evaluation

Testing focuses on two important areas:

1. Natural-language query interpretation.
2. Deterministic recommendation behaviour.

## 20.1 Test suite

The automated suite includes tests for:

### AI interpreter

- Initial constraint extraction.
- Follow-up context preservation.
- Adding NFC as a requirement.
- Removing only the requested budget constraint.
- Independent search requests.
- Distinguishing RAM from storage.

### Recommendation engine

- Selecting the most expensive product.
- Selecting the most expensive product from a natural-language sentence.
- Returning the cheapest products.
- Returning multiple requested results.
- Showing all matching products.
- Battery preference handling.
- Hard filtering.
- Handling unknown values.
- Preventing products with missing storage from incorrectly satisfying storage requirements.

## 20.2 Latest recorded test results

<details>
<summary><strong>Automated test execution</strong></summary>

| Metric | Result |
|---|---:|
| Tests collected | 14 |
| Passed | 14 |
| Failed | 0 |
| Total test coverage | 37% |
| Recorded runtime | 34.72 seconds |

</details>

The recorded result is from the latest reported local test run. Coverage is not a claim of complete application coverage.

## 20.3 Test execution

```bash
python -m pytest tests/ -v
```

With coverage:

```bash
python -m pytest tests/ -v --cov=src --cov-report=term-missing
```

## 20.4 Manual application validation

The following application workflows were manually exercised:

| Workflow | Validation |
|---|---|
| Catalogue browsing | Checked |
| Pagination | Checked |
| Stock filtering | Checked |
| AI-powered search | Checked |
| Conversational refinement | Checked |
| Product comparison | Checked |
| Cart quantity changes | Checked |
| Checkout preview | Checked |

These checks represent manual smoke testing, not a claim of exhaustive end-to-end automation.

## 20.5 Evaluation philosophy

A shopping assistant should be evaluated on more than whether it can produce a fluent response.

Important evaluation dimensions include:

| Dimension | Evaluation question |
|---|---|
| Interpretation | Did the system understand the request? |
| Constraint correctness | Were mandatory requirements enforced? |
| Context preservation | Were relevant previous requirements retained? |
| Context modification | Were requested changes applied correctly? |
| Recommendation relevance | Were suitable products prioritised? |
| Explanation quality | Were recommendation reasons grounded in data? |
| Reliability | Did the fallback behaviour work for supported patterns? |
| User experience | Could users complete the shopping workflow? |

---

# 21. Engineering Decisions and Trade-offs

The project involved several deliberate engineering trade-offs.

## 21.1 LLM versus deterministic logic

| Approach | Strength | Limitation |
|---|---|---|
| LLM-only recommendations | Flexible language understanding | Can produce inconsistent or unsupported decisions |
| Rule-only search | Predictable constraint enforcement | Limited natural-language flexibility |
| Hybrid architecture | Combines language understanding with deterministic filtering | Requires coordination between interpretation and application logic |

**Decision:** Use a hybrid approach.

The model interprets the request; Python determines product eligibility.

## 21.2 Local model versus hosted API

| Local inference | Hosted inference |
|---|---|
| Avoids per-request hosted API charges | Can offer managed infrastructure |
| Runs on local hardware | Requires external service access |
| Provides more local control | Introduces external provider dependency |
| Hardware resources limit performance | Pricing and usage limits may apply |

**Decision:** Use Ollama and Llama 3.2 for local inference.

The trade-off is dependence on local hardware and the availability of the Ollama service.

## 21.3 Structured filtering versus RAG

**Decision:** Use structured filtering because the current catalogue is tabular and the main requirements are exact numerical or categorical conditions.

A vector database would add complexity without replacing deterministic constraint checks.

## 21.4 Streamlit versus separate frontend and backend

**Decision:** Use Streamlit for the prototype.

This reduces initial infrastructure and implementation overhead.

A larger production application could separate the frontend, backend API, database and model-serving components.

## 21.5 Scope prioritisation

The implementation prioritises a functioning shopping journey:

1. Catalogue access.
2. Natural-language search.
3. Constraint extraction.
4. Product filtering.
5. Recommendation ranking.
6. Comparison.
7. Cart operations.
8. Checkout preview.
9. Automated tests.

Production payment integration, live inventory, merchant integrations and advanced personalisation remain outside the current prototype scope.

---

# 22. Performance and Concurrency Considerations

The current application is a local prototype. It has not been benchmarked as a production multi-user system.

Several considerations become important when scaling it.

## 22.1 Model inference

LLM inference is likely to be one of the more resource-intensive operations.

Response time depends on:

- Available CPU and GPU resources.
- Model size.
- Prompt length.
- Generated response length.
- Concurrent inference requests.
- Ollama runtime configuration.

## 22.2 Catalogue operations

Structured filtering and ranking are conceptually simpler than LLM inference.

For the current catalogue, direct in-memory processing is an appropriate prototype approach.

Larger catalogues may require database-backed queries and indexing.

## 22.3 Concurrent users

A multi-user deployment introduces additional concerns:

- Shared model-serving resources.
- Concurrent inference requests.
- Session isolation.
- Cart state isolation.
- Request queuing.
- Resource limits.
- Error handling.

The current prototype should not be interpreted as having verified production concurrency capacity.

## 22.4 Potential scaling architecture

A future deployment could separate responsibilities:

```mermaid
flowchart TB
    USER(["Users"]) --> FRONTEND["Web Frontend"]
    FRONTEND --> API["Application API"]

    API --> SESSION["Session and Cart State"]
    API --> QUERY["Query Interpretation Service"]
    QUERY --> MODEL["LLM Service"]

    API --> REC["Recommendation Service"]
    REC --> DB[("Product Database")]

    API --> CACHE[("Optional Cache")]

    style USER fill:#EADFFF,stroke:#805AD5,color:#35205B
    style FRONTEND fill:#DDEBFF,stroke:#3973C6,color:#173B70
    style API fill:#DDF7EE,stroke:#279B79,color:#145B48
    style SESSION fill:#FCE1F1,stroke:#C45D99,color:#713354
    style QUERY fill:#FFF1D9,stroke:#D99A36,color:#704A13
    style MODEL fill:#E5E7FF,stroke:#7377CE,color:#30336F
    style REC fill:#FFF4CC,stroke:#D6A62B,color:#70520A
    style DB fill:#DDF4DF,stroke:#4B9B58,color:#24572C
    style CACHE fill:#EEEEEE,stroke:#777777,color:#333333
```

This diagram represents a possible future architecture, not the current deployed implementation.

---

# 23. Security, Privacy and Cost Considerations

## 23.1 Local inference

Using Ollama avoids sending every query to a paid hosted LLM API.

It does not, by itself, make the entire application production-secure.

## 23.2 Catalogue confidentiality

The assignment-provided catalogue workbook is excluded from the repository.

The workbook should not be committed to a public repository or included in an unauthorised distribution.

## 23.3 User and session data

A production implementation would require a more complete approach to:

- User authentication.
- Session management.
- Cart persistence.
- Access control.
- Data retention.
- Privacy policies.
- Logging and monitoring.

These are not claimed as completed production features.

## 23.4 Cost considerations

The current design minimises reliance on paid infrastructure by using:

- Open-source Python libraries.
- Streamlit.
- Local Ollama inference.
- A local catalogue.

However, local inference still has hardware and electricity costs.

A production deployment would also introduce hosting, storage, monitoring and potentially model-serving costs.

---

# 24. Limitations

ShopCircle is a functional prototype, not a production-ready e-commerce platform.

Current limitations include:

1. Recommendations depend on the quality and completeness of the supplied catalogue.
2. Natural-language interpretation is limited by the model and supported query patterns.
3. The fallback parser does not provide the full flexibility of an LLM.
4. Local inference performance depends on available hardware.
5. The application has not undergone production-scale concurrency testing.
6. Product prices and stock information are not connected to live merchants.
7. The checkout workflow is a preview, not a real transaction.
8. Cart and session behaviour should not be assumed to provide persistent production storage.
9. Automated test coverage is currently 37%, so substantial areas still require additional tests.
10. No production deployment or live merchant integration is claimed.

Being explicit about these limitations is important: a working prototype should not be presented as a production commerce platform.

---

# 25. Future Improvements

Potential improvements are organised by engineering priority.

| Priority | Area | Improvement |
|---|---|---|
| High | Testing | Increase automated test coverage |
| High | Query interpretation | Expand supported natural-language patterns |
| High | Reliability | Add more robust model error handling |
| High | Evaluation | Add recommendation-quality metrics |
| Medium | Personalisation | Store user preferences |
| Medium | Catalogue | Support additional product categories |
| Medium | Performance | Optimise catalogue operations |
| Medium | Persistence | Add a database-backed cart |
| Medium | Deployment | Deploy the application to cloud infrastructure |
| Future | Integrations | Connect live merchant inventory |
| Future | Commerce | Integrate a secure payment provider |
| Future | Social shopping | Introduce collaborative product discovery |

## Potential evaluation metrics

Future recommendation evaluation could include:

- Precision at K.
- Recall at K.
- Constraint violation rate.
- Recommendation coverage.
- Query interpretation accuracy.
- Follow-up context accuracy.
- End-to-end response latency.

For mandatory constraints, the most important correctness measure is whether an ineligible product is incorrectly recommended.

A possible metric is:

\[
\text{Constraint Violation Rate}
=
\frac{\text{Ineligible recommended products}}
{\text{Total recommended products}}
\]

A lower violation rate indicates better enforcement of mandatory constraints.

These are proposed evaluation metrics; they are not reported experimental results from the current implementation.

---

# 26. Installation and Setup

## Prerequisites

- Python 3.11 or later.
- Git.
- Ollama.
- Llama 3.2 model.
- Authorised local catalogue workbook.

## Step 1: Clone the repository

```bash
git clone https://github.com/zmuskan/shopcircle.git
cd shopcircle
```

## Step 2: Create a virtual environment

### Windows

```bash
python -m venv .venv
.venv\Scripts\activate
```

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
```

## Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

## Step 4: Install Ollama

Download Ollama:

https://ollama.com/download

Pull the model:

```bash
ollama pull llama3.2
```

Ensure the Ollama service is running before using AI-powered search.

## Step 5: Add the catalogue

Place the authorised catalogue workbook at:

```text
data/catalogue.xlsx
```

The workbook is not distributed through this repository.

---

# 27. Running the Application

Run:

```bash
python -m streamlit run app.py
```

Open the local URL displayed in the terminal.

Typically:

```text
http://localhost:8501
```

---

# 28. Running Tests

Run the complete test suite:

```bash
python -m pytest tests/ -v
```

Run with coverage:

```bash
python -m pytest tests/ -v --cov=src --cov-report=term-missing
```

Latest recorded test result:

```text
14 tests collected
14 passed
0 failed
Total coverage: 37%
Runtime: 34.72 seconds
```

Coverage and runtime are based on the recorded local test run and may vary between environments.

---

# 29. Demonstration Walkthrough

A concise demonstration can follow this sequence.

| Sequence | Demonstration | What it establishes |
|---|---|---|
| 1 | Open ShopCircle | Application interface |
| 2 | Browse the catalogue | Product discovery |
| 3 | Enter a natural-language query | AI interpretation |
| 4 | Add a follow-up requirement | Context preservation |
| 5 | Compare products | Decision support |
| 6 | Add products to cart | Shopping workflow |
| 7 | Change quantities | Cart interaction |
| 8 | Open checkout preview | End-to-end prototype journey |

### Suggested demonstration narration

**Introduction**

"ShopCircle is a conversational smartphone shopping assistant. It helps users discover and compare products using natural-language requirements."

**Search**

"Instead of manually selecting filters, a user can describe their budget, specifications and preferences. Shoppie interprets the request and passes structured requirements to the recommendation engine."

**Recommendation logic**

"The system separates mandatory constraints from preferences. Mandatory requirements are enforced through deterministic filtering, and eligible products are ranked according to user preferences."

**Refinement**

"Users can continue the conversation to add or remove requirements without rebuilding their entire search."

**Shopping workflow**

"Users can browse products, compare up to three options, manage a cart and review a checkout preview."

**Engineering explanation**

"The architecture uses a local Llama model through Ollama for language interpretation and Python for deterministic recommendation logic. The automated tests cover the interpreter and recommendation engine."

**Closing**

"The goal is to make product discovery more conversational while keeping product selection grounded in structured catalogue data."

---

# 30. AI-Assisted Development Disclosure

AI-assisted development tools may support implementation, debugging, documentation and code review.

The important distinction is between using an AI tool as a development aid and delegating responsibility for the final implementation.

For this project, the final implementation should be reviewed and validated by the developer.

The technical decisions documented here include:

- Separating language interpretation from deterministic recommendation logic.
- Applying mandatory filters before preference ranking.
- Using a fallback parser for supported query patterns.
- Avoiding unnecessary vector infrastructure for structured catalogue data.
- Testing query interpretation and recommendation behaviour.
- Clearly distinguishing a checkout preview from real payment processing.

**Disclosure note:** List the AI tools actually used during development and the specific tasks they supported when completing the challenge submission. Do not claim a tool was used if it was not.

---

# 31. Challenge Submission Notes

## Submission contents

The project submission should include:

- Private GitHub repository or permitted ZIP archive.
- Source code.
- README documentation.
- Automated test results.
- Evaluation notes.
- Approximate development time.
- Demonstration video within the challenge's three-minute limit.

## Repository and data handling

The repository is private.

The assignment-provided catalogue workbook is excluded from version control.

The README documents how an authorised local copy is added for execution.

## Approximate development time

Record the actual development time spent on the implementation before submitting.

Do not substitute an estimated or invented number for tracked time.

## Evaluation transparency

The documented test results reflect the latest recorded local run.

The project does not claim:

- Complete test coverage.
- Production-scale performance.
- Live merchant integration.
- Real payment processing.
- Production deployment.
- Verified multi-user concurrency.

The prototype is evaluated as a working conversational shopping experience with an explicit recommendation methodology, implementation structure, tests and documented engineering trade-offs.

---

# 32. Author

<div align="center">

## Zaiba Muskan

**Aspiring Data & AI Engineer**

Interested in building practical applications that combine data processing, AI systems and user-focused software engineering.

<br/>

[![GitHub](https://img.shields.io/badge/GitHub-zmuskan-181717?style=for-the-badge&logo=github)](https://github.com/zmuskan)

<br/>

**SHOPCIRCLE**

### DISCOVER · COMPARE · SHOP TOGETHER

<sub>Built with Python, Streamlit and local AI inference.</sub>

</div>

---

<div align="center">

**Thank you for exploring ShopCircle.**

</div><div align="center">

# 🛍️ SHOPCIRCLE

### DISCOVER · COMPARE · SHOP TOGETHER

**An AI-powered conversational smartphone shopping assistant**

<br/>

<img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" />
<img src="https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" />
<img src="https://img.shields.io/badge/Ollama-000000?style=for-the-badge&logo=ollama&logoColor=white" />
<img src="https://img.shields.io/badge/Llama_3.2-7B61FF?style=for-the-badge" />
<img src="https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white" />

<br/><br/>

**Website:** ShopCircle  
**AI Shopping Assistant:** Shoppie  
**Repository:** [github.com/zmuskan/shopcircle](https://github.com/zmuskan/shopcircle)

</div>

---

# 📑 Table of Contents

1. [Project Overview](#1-project-overview)
2. [Problem Statement](#2-problem-statement)
3. [Product Vision and Objectives](#3-product-vision-and-objectives)
4. [Solution Overview](#4-solution-overview)
5. [Core Features](#5-core-features)
6. [System Architecture](#6-system-architecture)
7. [End-to-End Application Flow](#7-end-to-end-application-flow)
8. [Technical Design and Implementation](#8-technical-design-and-implementation)
9. [Natural-Language Query Interpretation](#9-natural-language-query-interpretation)
10. [Conversational Context Management](#10-conversational-context-management)
11. [Recommendation Engine](#11-recommendation-engine)
12. [Filtering and Ranking Methodology](#12-filtering-and-ranking-methodology)
13. [Recommendation Explanations](#13-recommendation-explanations)
14. [Why Structured Filtering Instead of RAG?](#14-why-structured-filtering-instead-of-rag)
15. [Shopping Experience and User Journey](#15-shopping-experience-and-user-journey)
16. [Cart and Checkout Workflow](#16-cart-and-checkout-workflow)
17. [Data Handling and Reliability](#17-data-handling-and-reliability)
18. [Technology Stack](#18-technology-stack)
19. [Project Structure](#19-project-structure)
20. [Testing and Evaluation](#20-testing-and-evaluation)
21. [Engineering Decisions and Trade-offs](#21-engineering-decisions-and-trade-offs)
22. [Performance and Concurrency Considerations](#22-performance-and-concurrency-considerations)
23. [Security, Privacy and Cost Considerations](#23-security-privacy-and-cost-considerations)
24. [Limitations](#24-limitations)
25. [Future Improvements](#25-future-improvements)
26. [Installation and Setup](#26-installation-and-setup)
27. [Running the Application](#27-running-the-application)
28. [Running Tests](#28-running-tests)
29. [Demonstration Walkthrough](#29-demonstration-walkthrough)
30. [AI-Assisted Development Disclosure](#30-ai-assisted-development-disclosure)
31. [Challenge Submission Notes](#31-challenge-submission-notes)
32. [Author](#32-author)

---

# 1. Project Overview

**ShopCircle** is a conversational shopping assistant that simplifies smartphone discovery, comparison and purchase decision-making.

The application combines a local language model with a deterministic product recommendation engine to translate natural-language shopping requests into structured product requirements.

Instead of manually navigating multiple filters, users can describe what they want in ordinary language.

For example:

> I need a 5G smartphone under ₹25,000 with at least 8GB RAM, 128GB storage and good battery life.

ShopCircle's AI assistant, **Shoppie**, interprets the request, extracts mandatory constraints and preferences, and passes the structured requirements to the recommendation engine.

The engine filters the catalogue, ranks eligible products and presents recommendations with explanations grounded in available product information.

Users can refine their search conversationally, browse the catalogue, compare smartphones, add products to a cart, adjust quantities and review a checkout preview.

## Product positioning

ShopCircle is designed around the idea of making shopping more conversational and less fragmented.

Its social-shopping positioning is reflected in the product identity and experience. It is an independent prototype, not an official MySocially integration.

### Product identity

| Element | Description |
|---|---|
| Product | ShopCircle |
| AI assistant | Shoppie |
| Domain | Smartphone shopping |
| Primary interaction | Conversational product discovery |
| Recommendation approach | AI interpretation + deterministic filtering and ranking |
| Interface | Streamlit |
| Language model | Llama 3.2 through Ollama |

---

# 2. Problem Statement

Online shopping provides access to large product catalogues, but finding the right product can still require substantial manual effort.

A customer evaluating smartphones may need to consider:

- Price and affordability
- RAM and internal storage
- Battery capacity
- Camera specifications
- Processor performance
- Display characteristics
- Connectivity requirements
- NFC availability
- Device weight
- Water resistance
- Product availability

Traditional filter-based interfaces require users to select these conditions individually.

The problem becomes more complicated when users express requirements in natural language or modify them during a search.

For example:

1. A user initially requests a smartphone under ₹25,000.
2. They add an 8GB RAM requirement.
3. They then request NFC.
4. They decide to remove the budget restriction.
5. They prioritise battery life.

A basic search interface may require the user to restart the process or manually reconstruct the filters.

A conversational shopping assistant should instead understand the intent behind each request and update the existing search state appropriately.

## Core problem

**How can a shopping application convert flexible natural-language requirements into reliable product recommendations without allowing language-model output to compromise mandatory product constraints?**

This is the central engineering problem addressed by ShopCircle.

---

# 3. Product Vision and Objectives

The objective is to build a working prototype that demonstrates a complete product-discovery workflow rather than a chatbot that merely discusses products.

The project focuses on five objectives.

| Objective | Intended outcome |
|---|---|
| Conversational discovery | Allow users to describe requirements naturally |
| Reliable recommendations | Enforce mandatory constraints programmatically |
| Preference relevance | Rank eligible products according to user priorities |
| Shopping interaction | Support browsing, comparison and cart operations |
| Engineering reliability | Test query interpretation and recommendation behaviour |

## Design principles

**1. Natural interaction**

Users should not need to understand database fields or technical product attributes before searching.

**2. Deterministic correctness**

Mandatory product requirements must be enforced by application logic, not left entirely to an LLM.

**3. Explainability**

Recommendations should have understandable reasons connected to catalogue attributes.

**4. Context preservation**

A follow-up should modify the existing request rather than unnecessarily discarding previous constraints.

**5. Graceful failure**

An unavailable or unreliable LLM should not automatically make the entire application unusable.

**6. Honest shopping workflow**

A checkout preview must not be represented as a real transaction or payment integration.

---

# 4. Solution Overview

ShopCircle uses a hybrid architecture:

- An LLM interprets natural-language shopping requests.
- A validation layer checks the interpreted requirements.
- A context-management layer handles conversational refinement.
- A deterministic recommendation engine applies mandatory filters.
- A ranking component prioritises suitable products.
- An explanation component produces catalogue-grounded recommendation reasons.
- Streamlit presents the results and shopping interactions.

The LLM is responsible for interpreting language.

Python is responsible for enforcing product-selection rules.

This separation is fundamental to the system design.

## High-level workflow

```mermaid
flowchart TD
    A(["👤 Customer"]) --> B["💬 Natural-language request"]
    B --> C["🧠 Shoppie: AI interpretation"]
    C --> D["📋 Structured requirements"]
    D --> E["🔍 Validation and context handling"]
    E --> F["⚙️ Recommendation engine"]
    F --> G["✅ Mandatory constraint filtering"]
    G --> H["⭐ Preference-based ranking"]
    H --> I["📱 Recommended products"]
    I --> J["⚖️ Compare products"]
    I --> K["🛒 Add to cart"]
    K --> L["💳 Checkout preview"]

    style A fill:#EADFFF,stroke:#805AD5,color:#35205B
    style B fill:#E1ECFF,stroke:#3973C6,color:#173B70
    style C fill:#DDF7EE,stroke:#279B79,color:#145B48
    style D fill:#FFF1D9,stroke:#D99A36,color:#704A13
    style E fill:#FCE1F1,stroke:#C45D99,color:#713354
    style F fill:#E5E7FF,stroke:#7377CE,color:#30336F
    style G fill:#FFE2E2,stroke:#D65B5B,color:#752929
    style H fill:#FFF4CC,stroke:#D6A62B,color:#70520A
    style I fill:#DDF4DF,stroke:#4B9B58,color:#24572C
    style J fill:#E1ECFF,stroke:#3973C6,color:#173B70
    style K fill:#FCE1F1,stroke:#C45D99,color:#713354
    style L fill:#DDF4DF,stroke:#4B9B58,color:#24572C
```

---

# 5. Core Features

## 5.1 Conversational smartphone discovery

Users can search using natural-language instructions.

Example:

> Find a smartphone below ₹30,000 with 8GB RAM, 256GB storage and 5G.

The query interpreter extracts the relevant requirements and passes them to the recommendation engine.

## 5.2 Follow-up search refinement

Users can modify an existing search.

Examples:

- "Only show phones with NFC."
- "Remove the budget restriction."
- "Prioritise battery life."
- "Show cheaper alternatives."
- "Show all matching phones."

The application attempts to preserve relevant existing constraints while applying the new instruction.

## 5.3 Mandatory product filtering

Supported product requirements include:

| Attribute | Filtering behaviour |
|---|---|
| Price | Maximum budget |
| RAM | Minimum RAM requirement |
| Storage | Minimum storage requirement |
| 5G | Required connectivity |
| NFC | Required feature |
| Weight | Maximum weight |
| Water resistance | Required capability |
| Stock | In-stock availability |

The filtering stage excludes products that fail mandatory requirements.

## 5.4 Preference-based recommendations

Users can express preferences such as:

- Good battery life
- Better camera
- Strong performance
- Better display
- Lightweight design
- Affordable alternatives

These preferences influence ranking after mandatory filtering.

## 5.5 Product catalogue browsing

Users can browse products without entering a conversational query.

The interface supports product cards, pagination and availability indicators.

## 5.6 Stock visibility

Product availability is presented clearly.

In-stock and out-of-stock products are visually distinguished.

Out-of-stock products should not be mistaken for currently available purchasing options.

## 5.7 Product comparison

Users can compare up to three smartphones.

The comparison interface presents relevant specifications side by side to support decision-making.

## 5.8 Shopping cart

Users can:

- Add products to the cart.
- Adjust quantities.
- Remove products.
- Review selected items.
- View the calculated subtotal.

## 5.9 Buy Now and checkout preview

The prototype supports a Buy Now interaction and checkout preview.

The checkout experience is demonstrative only.

There is no live payment processing, merchant order creation or actual purchase.

---

# 6. System Architecture

The architecture separates user interaction, language interpretation, recommendation logic and catalogue access.

```mermaid
flowchart TB
    USER(["👤 User"])

    subgraph PRESENTATION["🎨 Presentation Layer"]
        APP["app.py"]
        UI["Streamlit UI"]
        CART["Cart and comparison"]
    end

    subgraph INTELLIGENCE["🧠 Query Intelligence Layer"]
        INTERPRETER["AI Query Interpreter"]
        OLLAMA["Ollama"]
        MODEL["Llama 3.2"]
        VALIDATION["Output validation"]
        CONTEXT["Conversation context"]
        FALLBACK["Deterministic query parser"]
    end

    subgraph RECOMMENDATION["⚙️ Recommendation Layer"]
        ENGINE["Recommendation Engine"]
        FILTER["Hard constraint filtering"]
        RANK["Preference ranking"]
        SELECT["Product selection"]
        EXPLAIN["Explanation generation"]
    end

    subgraph DATA["📦 Data Layer"]
        LOADER["Data loader"]
        CATALOGUE[("Smartphone catalogue")]
    end

    USER --> APP
    APP --> UI
    UI --> INTERPRETER
    UI --> CART

    INTERPRETER --> OLLAMA
    OLLAMA --> MODEL
    MODEL --> VALIDATION
    VALIDATION --> CONTEXT
    INTERPRETER -. "Fallback" .-> FALLBACK

    CONTEXT --> ENGINE
    FALLBACK --> ENGINE

    ENGINE --> FILTER
    FILTER --> RANK
    RANK --> SELECT
    SELECT --> EXPLAIN

    LOADER --> CATALOGUE
    CATALOGUE --> ENGINE

    EXPLAIN --> UI
    UI --> USER

    style PRESENTATION fill:#F1EAFE,stroke:#805AD5,color:#35205B
    style INTELLIGENCE fill:#E7F2FF,stroke:#3973C6,color:#173B70
    style RECOMMENDATION fill:#E5F7EF,stroke:#279B79,color:#145B48
    style DATA fill:#FFF3DF,stroke:#D99A36,color:#704A13
```

## Architectural responsibilities

| Component | Responsibility |
|---|---|
| Presentation layer | User interaction and visual rendering |
| Query interpreter | Natural-language understanding |
| Ollama | Local model execution |
| Llama 3.2 | Request interpretation |
| Validation | Check model output before use |
| Context management | Preserve and update search requirements |
| Fallback parser | Interpret supported queries without successful LLM inference |
| Recommendation engine | Coordinate product selection |
| Filtering | Enforce mandatory requirements |
| Ranking | Prioritise eligible products |
| Explanation generation | Produce catalogue-grounded reasons |
| Data loader | Read and prepare catalogue data |

---

# 7. End-to-End Application Flow

A typical recommendation request follows this sequence.

```mermaid
sequenceDiagram
    actor User
    participant UI as Streamlit UI
    participant AI as Query Interpreter
    participant LLM as Ollama / Llama 3.2
    participant Engine as Recommendation Engine
    participant Data as Product Catalogue

    User->>UI: Enter shopping request
    UI->>AI: Submit natural-language query
    AI->>LLM: Request structured interpretation
    LLM-->>AI: Structured requirements
    AI->>AI: Validate and merge context
    AI->>Engine: Pass search constraints
    Engine->>Data: Access catalogue records
    Data-->>Engine: Product data
    Engine->>Engine: Apply hard filters
    Engine->>Engine: Rank eligible products
    Engine->>Engine: Generate explanations
    Engine-->>UI: Ranked recommendations
    UI-->>User: Display product cards
```

## Failure and fallback flow

```mermaid
flowchart TD
    A["User submits query"] --> B["Attempt LLM interpretation"]
    B --> C{"Valid structured output?"}

    C -->|Yes| D["Validate requirements"]
    C -->|No| E["Use deterministic fallback parser"]

    D --> F["Recommendation engine"]
    E --> F

    F --> G["Apply hard filters"]
    G --> H["Rank eligible products"]
    H --> I["Display results"]

    style A fill:#EADFFF,stroke:#805AD5,color:#35205B
    style B fill:#DDEBFF,stroke:#3973C6,color:#173B70
    style C fill:#FFF1D9,stroke:#D99A36,color:#704A13
    style D fill:#DDF7EE,stroke:#279B79,color:#145B48
    style E fill:#FFE2E2,stroke:#D65B5B,color:#752929
    style F fill:#E5E7FF,stroke:#7377CE,color:#30336F
    style G fill:#FFF4CC,stroke:#D6A62B,color:#70520A
    style H fill:#FCE1F1,stroke:#C45D99,color:#713354
    style I fill:#DDF4DF,stroke:#4B9B58,color:#24572C
```

The fallback parser is not intended to replace the language model's full natural-language capability. It provides a deterministic alternative for supported query patterns.

---

# 8. Technical Design and Implementation

The application is organised into Python modules with distinct responsibilities.

## 8.1 Application entry point

`app.py`

Responsibilities:

- Initialise the Streamlit application.
- Load the relevant application components.
- Coordinate the user interface and recommendation workflow.
- Manage application-level interactions.

## 8.2 AI query interpreter

`src/ai_query_interpreter.py`

Responsibilities:

- Communicate with the local Ollama model.
- Interpret natural-language shopping requests.
- Extract structured product requirements.
- Handle conversational search instructions.
- Return interpreted requirements for downstream validation.

## 8.3 Deterministic query parser

`src/query_parser.py`

Responsibilities:

- Recognise supported query patterns.
- Extract common shopping constraints.
- Provide a fallback when AI interpretation is unsuccessful.
- Reduce dependence on successful LLM inference for supported patterns.

## 8.4 Data loader

`src/data_loader.py`

Responsibilities:

- Load the smartphone catalogue.
- Prepare catalogue data for recommendation processing.
- Support consistent downstream access to product attributes.

## 8.5 Recommendation engine

`src/recommendation_engine.py`

Responsibilities:

- Coordinate recommendation processing.
- Apply mandatory constraints.
- Integrate ranking behaviour.
- Return eligible recommendations.

## 8.6 Ranking module

`src/ranking.py`

Responsibilities:

- Prioritise eligible products.
- Apply preference-oriented ranking.
- Support affordability and product-attribute priorities.

## 8.7 Explanation module

`src/explanations.py`

Responsibilities:

- Generate recommendation explanations.
- Connect recommendation reasons to catalogue attributes.
- Avoid presenting unsupported specifications as product facts.

## 8.8 User interface

`src/ui.py`

Responsibilities:

- Render catalogue and recommendation cards.
- Display product specifications.
- Support pagination and availability indicators.
- Present comparison and shopping interactions.
- Support cart and checkout-preview workflows.

---

# 9. Natural-Language Query Interpretation

Natural-language interpretation is the first intelligence component in the recommendation pipeline.

The purpose is to translate an informal shopping request into structured requirements that the Python recommendation engine can process.

## Example

**User input:**

> I need a phone under ₹25,000 with 8GB RAM, 128GB storage, 5G and good battery life.

The interpreter should identify:

| Field | Requirement | Type |
|---|---|---|
| Budget | ₹25,000 maximum | Hard constraint |
| RAM | Minimum 8GB | Hard constraint |
| Storage | Minimum 128GB | Hard constraint |
| Connectivity | 5G required | Hard constraint |
| Battery | High priority | Soft preference |

## Interpretation pipeline

```mermaid
flowchart TD
    A["Natural-language input"] --> B["Prompt construction"]
    B --> C["Llama 3.2 inference"]
    C --> D["Structured response"]
    D --> E["Parse response"]
    E --> F{"Valid output?"}
    F -->|Yes| G["Normalise requirements"]
    F -->|No| H["Fallback parser"]
    G --> I["Recommendation-ready query"]
    H --> I

    style A fill:#EADFFF,stroke:#805AD5,color:#35205B
    style B fill:#DDEBFF,stroke:#3973C6,color:#173B70
    style C fill:#DDF7EE,stroke:#279B79,color:#145B48
    style D fill:#FFF1D9,stroke:#D99A36,color:#704A13
    style E fill:#FCE1F1,stroke:#C45D99,color:#713354
    style F fill:#FFF4CC,stroke:#D6A62B,color:#70520A
    style G fill:#DDF4DF,stroke:#4B9B58,color:#24572C
    style H fill:#FFE2E2,stroke:#D65B5B,color:#752929
    style I fill:#E5E7FF,stroke:#7377CE,color:#30336F
```

## Why structured interpretation matters

A language model is good at interpreting flexible language, but it should not independently decide which products are eligible.

For example, the phrase:

> At least 8GB RAM and 128GB storage.

Contains two distinct constraints.

The application must not confuse RAM with internal storage.

Structured interpretation makes these requirements explicit before product filtering begins.

---

# 10. Conversational Context Management

A shopping conversation is not necessarily a collection of independent searches.

Users often modify an existing request.

For example:

**Turn 1**

> Find a 5G phone under ₹25,000 with 8GB RAM.

**Turn 2**

> It should also have NFC.

**Turn 3**

> Remove the budget restriction.

The expected behaviour is:

| Requirement | After turn 1 | After turn 2 | After turn 3 |
|---|---|---|---|
| 5G | Required | Required | Required |
| RAM | 8GB minimum | 8GB minimum | 8GB minimum |
| NFC | Not specified | Required | Required |
| Budget | ₹25,000 | ₹25,000 | Removed |

This demonstrates why context handling must distinguish between:

- Adding a requirement
- Modifying a requirement
- Removing a requirement
- Starting a new search

## Context-management principle

A follow-up should modify only the relevant part of the existing search state.

An independent request should not unintentionally inherit unrelated constraints from an earlier search.

This is particularly important when interpreting short instructions such as:

- "Remove that."
- "Add NFC."
- "Make it cheaper."
- "Show all."
- "Start again."

The interpreter and application logic work together to produce the updated search requirements.

---

# 11. Recommendation Engine

The recommendation engine is responsible for converting structured requirements into a ranked product list.

It uses a two-stage approach:

1. Mandatory constraint filtering.
2. Preference-based ranking.

This separation is intentional.

A recommendation system should not allow a strong preference score to compensate for failure to satisfy an essential requirement.

## Recommendation pipeline

```mermaid
flowchart TD
    A["Structured user requirements"] --> B["Catalogue records"]
    B --> C["Data and attribute handling"]
    C --> D["Hard constraint filtering"]
    D --> E["Eligible product set"]
    E --> F["Preference-based ranking"]
    F --> G["Recommendation selection"]
    G --> H["Explanation generation"]
    H --> I["Ranked product results"]

    style A fill:#EADFFF,stroke:#805AD5,color:#35205B
    style B fill:#E1ECFF,stroke:#3973C6,color:#173B70
    style C fill:#E0F7F1,stroke:#279B79,color:#145B48
    style D fill:#FFE2E2,stroke:#D65B5B,color:#752929
    style E fill:#DDF4DF,stroke:#4B9B58,color:#24572C
    style F fill:#FFF4CC,stroke:#D6A62B,color:#70520A
    style G fill:#E5E7FF,stroke:#7377CE,color:#30336F
    style H fill:#FCE1F1,stroke:#C45D99,color:#713354
    style I fill:#DDF4DF,stroke:#4B9B58,color:#24572C
```

---

# 12. Filtering and Ranking Methodology

## 12.1 Hard constraints

Hard constraints are non-negotiable conditions.

Examples:

- Maximum budget
- Minimum RAM
- Minimum storage
- Required 5G connectivity
- Required NFC support
- Maximum weight
- Required water resistance
- Stock availability

A product that violates a mandatory condition should not enter the eligible recommendation set.

### Mathematical representation

Let:

- \(P\) represent the complete product catalogue.
- \(p\) represent an individual product.
- \(C_i(p)\) represent the \(i\)-th mandatory constraint.

The eligible product set is:

\[
P_{\text{eligible}} =
\{p \in P \mid C_i(p)=1 \;\; \forall i\}
\]

In other words, a product is eligible only when it satisfies every applicable mandatory constraint.

For a maximum-budget requirement:

\[
C_{\text{budget}}(p)=
\begin{cases}
1 & \text{if price}(p)\leq B\\
0 & \text{otherwise}
\end{cases}
\]

For a minimum RAM requirement:

\[
C_{\text{RAM}}(p)=
\begin{cases}
1 & \text{if RAM}(p)\geq R_{\min}\\
0 & \text{otherwise}
\end{cases}
\]

The actual filtering implementation applies the supported catalogue attributes and handles missing or unknown values conservatively.

## 12.2 Soft preferences

Soft preferences describe what the user would like, rather than what is absolutely required.

Examples:

- Better battery life
- Better camera
- Stronger performance
- Better display
- Lower weight
- Greater affordability

These preferences influence ranking after hard filtering.

## 12.3 Ranking theory

A general preference-ranking model can be represented as:

\[
S(p)=\sum_{j=1}^{n} w_j f_j(p)
\]

Where:

- \(S(p)\) is the preference score for product \(p\).
- \(w_j\) is the importance assigned to preference \(j\).
- \(f_j(p)\) represents the product's relative suitability for that preference.
- \(n\) is the number of considered preferences.

This equation describes the general ranking concept. It should not be interpreted as a claim that every attribute is converted into a calibrated numerical score in the current implementation.

The implemented ranking logic prioritises eligible products using the supported ranking rules and user preferences.

## 12.4 Why filtering comes first

Consider three hypothetical products:

| Product | Price | RAM | Battery |
|---|---:|---:|---|
| Phone A | ₹22,000 | 8GB | Good |
| Phone B | ₹28,000 | 12GB | Excellent |
| Phone C | ₹24,000 | 8GB | Very good |

User requirements:

- Budget: ₹25,000 maximum
- RAM: At least 8GB
- Preference: Best battery

Phone B may have the strongest battery, but it violates the mandatory budget.

It must therefore be excluded.

The eligible products are Phone A and Phone C.

The preference-ranking stage then determines which eligible product better matches the battery preference.

**The core principle: eligibility first, preference second.**

## 12.5 Missing and unknown values

Missing catalogue values require careful treatment.

For example, if storage capacity is unknown, the system should not assume that the product satisfies a minimum-storage requirement.

This avoids false-positive recommendations.

The same principle applies to other mandatory specifications.

---

# 13. Recommendation Explanations

A recommendation is more useful when the user understands why the product appeared.

ShopCircle provides explanations based on available catalogue information.

Examples of useful explanation categories:

- Meets the requested budget.
- Satisfies the minimum RAM requirement.
- Supports the requested connectivity.
- Matches the preferred battery characteristic.
- Is available in stock.

## Grounding principle

The explanation layer should use product attributes rather than inventing specifications.

If the catalogue does not contain a specification, the system should not present that specification as a verified fact.

This helps separate:

- Catalogue-supported product facts.
- User preferences.
- Recommendation reasoning.
- Information that is unavailable.

---

# 14. Why Structured Filtering Instead of RAG?

One of the important architectural decisions in ShopCircle is the decision not to introduce a vector database or a retrieval-augmented generation pipeline for the current catalogue.

## 14.1 Understanding the data

The smartphone catalogue is primarily structured data.

It contains attributes such as:

- Product name
- Price
- RAM
- Storage
- Battery
- Camera
- Connectivity
- Availability

These attributes can be queried directly.

A request such as:

> Show phones below ₹25,000 with at least 8GB RAM and 5G.

Can be represented as a structured filtering operation.

## 14.2 Where RAG is useful

Retrieval-augmented generation is useful when an application needs to retrieve relevant information from unstructured sources such as:

- Product manuals
- Long-form descriptions
- Technical documentation
- Reviews
- Policy documents
- Frequently asked questions

In those situations, semantic retrieval can help identify relevant passages.

## 14.3 Why it was not necessary here

For the current use case, introducing embeddings and a vector database would add:

- Embedding generation
- Vector storage
- Similarity retrieval
- Retrieval configuration
- Additional infrastructure
- More failure points

It would not replace the need for exact numerical filtering.

For example, semantic similarity alone is not a reliable mechanism for enforcing a strict maximum price.

## 14.4 Chosen approach

| Requirement | Chosen method |
|---|---|
| Understand natural language | LLM |
| Extract structured requirements | Query interpreter |
| Enforce price limits | Deterministic filtering |
| Enforce RAM and storage | Deterministic filtering |
| Check required features | Deterministic filtering |
| Prioritise preferences | Ranking logic |
| Explain recommendations | Catalogue-grounded explanations |

**Engineering decision:** Use the LLM where language understanding is valuable and deterministic Python logic where correctness and exact constraints matter.

RAG could become relevant if the product scope expands to include unstructured product documentation, reviews or large collections of descriptive content.

---

# 15. Shopping Experience and User Journey

ShopCircle is designed as more than a conversational search box.

The application supports a sequence of shopping activities.

```mermaid
flowchart TD
    A(["🏠 Open ShopCircle"]) --> B["Browse smartphone catalogue"]
    B --> C["Ask Shoppie for recommendations"]
    C --> D["Review ranked products"]
    D --> E{"Need refinement?"}

    E -->|Yes| F["Modify search conversationally"]
    F --> C

    E -->|No| G{"Next action"}

    G -->|Compare| H["Compare up to 3 products"]
    G -->|Add to cart| I["Shopping cart"]
    G -->|Buy now| J["Checkout preview"]

    H --> I
    I --> K["Adjust quantities or remove items"]
    K --> J

    J --> L(["Review prototype checkout"])

    style A fill:#EADFFF,stroke:#805AD5,color:#35205B
    style B fill:#E1ECFF,stroke:#3973C6,color:#173B70
    style C fill:#DDF7EE,stroke:#279B79,color:#145B48
    style D fill:#FFF4CC,stroke:#D6A62B,color:#70520A
    style E fill:#FFF1D9,stroke:#D99A36,color:#704A13
    style F fill:#FCE1F1,stroke:#C45D99,color:#713354
    style G fill:#E5E7FF,stroke:#7377CE,color:#30336F
    style H fill:#E1ECFF,stroke:#3973C6,color:#173B70
    style I fill:#DDF4DF,stroke:#4B9B58,color:#24572C
    style J fill:#FCE1F1,stroke:#C45D99,color:#713354
    style K fill:#FFF4CC,stroke:#D6A62B,color:#70520A
    style L fill:#DDF4DF,stroke:#4B9B58,color:#24572C
```

## User journey stages

| Stage | User action | Application response |
|---|---|---|
| Discovery | Opens catalogue | Displays available products |
| Search | Describes requirements | Interprets query |
| Recommendation | Reviews results | Shows matching products |
| Refinement | Adds or removes conditions | Updates search |
| Comparison | Selects products | Displays comparison |
| Cart | Adds products | Updates cart |
| Checkout | Reviews order | Shows checkout preview |

---

# 16. Cart and Checkout Workflow

The shopping workflow includes cart management and a checkout preview.

## Cart operations

- Add a product.
- Increase or decrease quantity.
- Remove a product.
- Review selected products.
- Calculate subtotal.

## Subtotal calculation

For products in a cart:

\[
\text{Subtotal}=\sum_{i=1}^{n}(q_i \times p_i)
\]

Where:

- \(q_i\) represents the quantity of product \(i\).
- \(p_i\) represents the catalogue price of product \(i\).
- \(n\) represents the number of cart line items.

## Checkout preview

The checkout preview provides a final review of the selected items and calculated subtotal.

It is a prototype interaction, not a production payment workflow.

### Explicit scope boundary

The current implementation does not claim to provide:

- Real payment processing
- Payment gateway integration
- Merchant order creation
- Live inventory reservation
- Shipment tracking
- Actual purchase confirmation

This distinction is important because a functional checkout preview is not equivalent to a production e-commerce transaction.

---

# 17. Data Handling and Reliability

The recommendation system depends on the quality and consistency of the product catalogue.

## Catalogue processing

The data-loading component prepares the spreadsheet data for downstream application logic.

The recommendation engine relies on product attributes to evaluate user requirements.

## Data-quality considerations

Important considerations include:

1. Missing values.
2. Numeric fields represented in inconsistent formats.
3. Different representations of boolean attributes.
4. Unknown product specifications.
5. Product availability.
6. Price and specification consistency.

## Reliability principle

The system should not silently treat missing information as proof that a product satisfies a mandatory requirement.

For example:

If a product's storage capacity is unavailable, it should not automatically pass a minimum-storage constraint.

This is a conservative recommendation strategy intended to reduce incorrect matches.

---

# 18. Technology Stack

| Technology | Role |
|---|---|
| Python | Application logic |
| Streamlit | Interactive web application |
| Pandas | Data processing |
| Ollama | Local LLM runtime |
| Llama 3.2 | Natural-language query interpretation |
| Requests | HTTP communication |
| OpenPyXL | Excel workbook handling |
| Pytest | Automated testing |
| Pytest-Cov | Test coverage measurement |

## Why this stack?

### Python

Provides the core application logic and integrates the data-processing and AI components.

### Streamlit

Enables rapid development of an interactive application without requiring a separate frontend framework and backend API architecture.

### Pandas

Provides convenient processing of structured catalogue records.

### Ollama

Allows the language model to run locally.

### Llama 3.2

Interprets conversational shopping requirements.

### Pytest

Provides repeatable automated tests for the interpreter and recommendation engine.

---

# 19. Project Structure

```text
shopcircle/
│
├── app.py
│
├── src/
│   ├── __init__.py
│   ├── ai_query_interpreter.py
│   ├── data_loader.py
│   ├── explanations.py
│   ├── query_parser.py
│   ├── ranking.py
│   ├── recommendation_engine.py
│   └── ui.py
│
├── tests/
│   ├── test_ai_interpreter.py
│   └── test_recommendation_engine.py
│
├── data/
│   └── catalogue.xlsx
│
├── requirements.txt
├── .gitignore
└── README.md
```

**Data note:** The catalogue workbook is local assignment-provided data and is intentionally excluded from Git version control. It must be obtained separately through the authorised source.

---

# 20. Testing and Evaluation

Testing focuses on two important areas:

1. Natural-language query interpretation.
2. Deterministic recommendation behaviour.

## 20.1 Test suite

The automated suite includes tests for:

### AI interpreter

- Initial constraint extraction.
- Follow-up context preservation.
- Adding NFC as a requirement.
- Removing only the requested budget constraint.
- Independent search requests.
- Distinguishing RAM from storage.

### Recommendation engine

- Selecting the most expensive product.
- Selecting the most expensive product from a natural-language sentence.
- Returning the cheapest products.
- Returning multiple requested results.
- Showing all matching products.
- Battery preference handling.
- Hard filtering.
- Handling unknown values.
- Preventing products with missing storage from incorrectly satisfying storage requirements.

## 20.2 Latest recorded test results

<details>
<summary><strong>Automated test execution</strong></summary>

| Metric | Result |
|---|---:|
| Tests collected | 14 |
| Passed | 14 |
| Failed | 0 |
| Total test coverage | 37% |
| Recorded runtime | 34.72 seconds |

</details>

The recorded result is from the latest reported local test run. Coverage is not a claim of complete application coverage.

## 20.3 Test execution

```bash
python -m pytest tests/ -v
```

With coverage:

```bash
python -m pytest tests/ -v --cov=src --cov-report=term-missing
```

## 20.4 Manual application validation

The following application workflows were manually exercised:

| Workflow | Validation |
|---|---|
| Catalogue browsing | Checked |
| Pagination | Checked |
| Stock filtering | Checked |
| AI-powered search | Checked |
| Conversational refinement | Checked |
| Product comparison | Checked |
| Cart quantity changes | Checked |
| Checkout preview | Checked |

These checks represent manual smoke testing, not a claim of exhaustive end-to-end automation.

## 20.5 Evaluation philosophy

A shopping assistant should be evaluated on more than whether it can produce a fluent response.

Important evaluation dimensions include:

| Dimension | Evaluation question |
|---|---|
| Interpretation | Did the system understand the request? |
| Constraint correctness | Were mandatory requirements enforced? |
| Context preservation | Were relevant previous requirements retained? |
| Context modification | Were requested changes applied correctly? |
| Recommendation relevance | Were suitable products prioritised? |
| Explanation quality | Were recommendation reasons grounded in data? |
| Reliability | Did the fallback behaviour work for supported patterns? |
| User experience | Could users complete the shopping workflow? |

---

# 21. Engineering Decisions and Trade-offs

The project involved several deliberate engineering trade-offs.

## 21.1 LLM versus deterministic logic

| Approach | Strength | Limitation |
|---|---|---|
| LLM-only recommendations | Flexible language understanding | Can produce inconsistent or unsupported decisions |
| Rule-only search | Predictable constraint enforcement | Limited natural-language flexibility |
| Hybrid architecture | Combines language understanding with deterministic filtering | Requires coordination between interpretation and application logic |

**Decision:** Use a hybrid approach.

The model interprets the request; Python determines product eligibility.

## 21.2 Local model versus hosted API

| Local inference | Hosted inference |
|---|---|
| Avoids per-request hosted API charges | Can offer managed infrastructure |
| Runs on local hardware | Requires external service access |
| Provides more local control | Introduces external provider dependency |
| Hardware resources limit performance | Pricing and usage limits may apply |

**Decision:** Use Ollama and Llama 3.2 for local inference.

The trade-off is dependence on local hardware and the availability of the Ollama service.

## 21.3 Structured filtering versus RAG

**Decision:** Use structured filtering because the current catalogue is tabular and the main requirements are exact numerical or categorical conditions.

A vector database would add complexity without replacing deterministic constraint checks.

## 21.4 Streamlit versus separate frontend and backend

**Decision:** Use Streamlit for the prototype.

This reduces initial infrastructure and implementation overhead.

A larger production application could separate the frontend, backend API, database and model-serving components.

## 21.5 Scope prioritisation

The implementation prioritises a functioning shopping journey:

1. Catalogue access.
2. Natural-language search.
3. Constraint extraction.
4. Product filtering.
5. Recommendation ranking.
6. Comparison.
7. Cart operations.
8. Checkout preview.
9. Automated tests.

Production payment integration, live inventory, merchant integrations and advanced personalisation remain outside the current prototype scope.

---

# 22. Performance and Concurrency Considerations

The current application is a local prototype. It has not been benchmarked as a production multi-user system.

Several considerations become important when scaling it.

## 22.1 Model inference

LLM inference is likely to be one of the more resource-intensive operations.

Response time depends on:

- Available CPU and GPU resources.
- Model size.
- Prompt length.
- Generated response length.
- Concurrent inference requests.
- Ollama runtime configuration.

## 22.2 Catalogue operations

Structured filtering and ranking are conceptually simpler than LLM inference.

For the current catalogue, direct in-memory processing is an appropriate prototype approach.

Larger catalogues may require database-backed queries and indexing.

## 22.3 Concurrent users

A multi-user deployment introduces additional concerns:

- Shared model-serving resources.
- Concurrent inference requests.
- Session isolation.
- Cart state isolation.
- Request queuing.
- Resource limits.
- Error handling.

The current prototype should not be interpreted as having verified production concurrency capacity.

## 22.4 Potential scaling architecture

A future deployment could separate responsibilities:

```mermaid
flowchart TB
    USER(["Users"]) --> FRONTEND["Web Frontend"]
    FRONTEND --> API["Application API"]

    API --> SESSION["Session and Cart State"]
    API --> QUERY["Query Interpretation Service"]
    QUERY --> MODEL["LLM Service"]

    API --> REC["Recommendation Service"]
    REC --> DB[("Product Database")]

    API --> CACHE[("Optional Cache")]

    style USER fill:#EADFFF,stroke:#805AD5,color:#35205B
    style FRONTEND fill:#DDEBFF,stroke:#3973C6,color:#173B70
    style API fill:#DDF7EE,stroke:#279B79,color:#145B48
    style SESSION fill:#FCE1F1,stroke:#C45D99,color:#713354
    style QUERY fill:#FFF1D9,stroke:#D99A36,color:#704A13
    style MODEL fill:#E5E7FF,stroke:#7377CE,color:#30336F
    style REC fill:#FFF4CC,stroke:#D6A62B,color:#70520A
    style DB fill:#DDF4DF,stroke:#4B9B58,color:#24572C
    style CACHE fill:#EEEEEE,stroke:#777777,color:#333333
```

This diagram represents a possible future architecture, not the current deployed implementation.

---

# 23. Security, Privacy and Cost Considerations

## 23.1 Local inference

Using Ollama avoids sending every query to a paid hosted LLM API.

It does not, by itself, make the entire application production-secure.

## 23.2 Catalogue confidentiality

The assignment-provided catalogue workbook is excluded from the repository.

The workbook should not be committed to a public repository or included in an unauthorised distribution.

## 23.3 User and session data

A production implementation would require a more complete approach to:

- User authentication.
- Session management.
- Cart persistence.
- Access control.
- Data retention.
- Privacy policies.
- Logging and monitoring.

These are not claimed as completed production features.

## 23.4 Cost considerations

The current design minimises reliance on paid infrastructure by using:

- Open-source Python libraries.
- Streamlit.
- Local Ollama inference.
- A local catalogue.

However, local inference still has hardware and electricity costs.

A production deployment would also introduce hosting, storage, monitoring and potentially model-serving costs.

---

# 24. Limitations

ShopCircle is a functional prototype, not a production-ready e-commerce platform.

Current limitations include:

1. Recommendations depend on the quality and completeness of the supplied catalogue.
2. Natural-language interpretation is limited by the model and supported query patterns.
3. The fallback parser does not provide the full flexibility of an LLM.
4. Local inference performance depends on available hardware.
5. The application has not undergone production-scale concurrency testing.
6. Product prices and stock information are not connected to live merchants.
7. The checkout workflow is a preview, not a real transaction.
8. Cart and session behaviour should not be assumed to provide persistent production storage.
9. Automated test coverage is currently 37%, so substantial areas still require additional tests.
10. No production deployment or live merchant integration is claimed.

Being explicit about these limitations is important: a working prototype should not be presented as a production commerce platform.

---

# 25. Future Improvements

Potential improvements are organised by engineering priority.

| Priority | Area | Improvement |
|---|---|---|
| High | Testing | Increase automated test coverage |
| High | Query interpretation | Expand supported natural-language patterns |
| High | Reliability | Add more robust model error handling |
| High | Evaluation | Add recommendation-quality metrics |
| Medium | Personalisation | Store user preferences |
| Medium | Catalogue | Support additional product categories |
| Medium | Performance | Optimise catalogue operations |
| Medium | Persistence | Add a database-backed cart |
| Medium | Deployment | Deploy the application to cloud infrastructure |
| Future | Integrations | Connect live merchant inventory |
| Future | Commerce | Integrate a secure payment provider |
| Future | Social shopping | Introduce collaborative product discovery |

## Potential evaluation metrics

Future recommendation evaluation could include:

- Precision at K.
- Recall at K.
- Constraint violation rate.
- Recommendation coverage.
- Query interpretation accuracy.
- Follow-up context accuracy.
- End-to-end response latency.

For mandatory constraints, the most important correctness measure is whether an ineligible product is incorrectly recommended.

A possible metric is:

\[
\text{Constraint Violation Rate}
=
\frac{\text{Ineligible recommended products}}
{\text{Total recommended products}}
\]

A lower violation rate indicates better enforcement of mandatory constraints.

These are proposed evaluation metrics; they are not reported experimental results from the current implementation.

---

# 26. Installation and Setup

## Prerequisites

- Python 3.11 or later.
- Git.
- Ollama.
- Llama 3.2 model.
- Authorised local catalogue workbook.

## Step 1: Clone the repository

```bash
git clone https://github.com/zmuskan/shopcircle.git
cd shopcircle
```

## Step 2: Create a virtual environment

### Windows

```bash
python -m venv .venv
.venv\Scripts\activate
```

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
```

## Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

## Step 4: Install Ollama

Download Ollama:

https://ollama.com/download

Pull the model:

```bash
ollama pull llama3.2
```

Ensure the Ollama service is running before using AI-powered search.

## Step 5: Add the catalogue

Place the authorised catalogue workbook at:

```text
data/catalogue.xlsx
```

The workbook is not distributed through this repository.

---

# 27. Running the Application

Run:

```bash
python -m streamlit run app.py
```

Open the local URL displayed in the terminal.

Typically:

```text
http://localhost:8501
```

---

# 28. Running Tests

Run the complete test suite:

```bash
python -m pytest tests/ -v
```

Run with coverage:

```bash
python -m pytest tests/ -v --cov=src --cov-report=term-missing
```

Latest recorded test result:

```text
14 tests collected
14 passed
0 failed
Total coverage: 37%
Runtime: 34.72 seconds
```

Coverage and runtime are based on the recorded local test run and may vary between environments.

---

# 29. Demonstration Walkthrough

A concise demonstration can follow this sequence.

| Sequence | Demonstration | What it establishes |
|---|---|---|
| 1 | Open ShopCircle | Application interface |
| 2 | Browse the catalogue | Product discovery |
| 3 | Enter a natural-language query | AI interpretation |
| 4 | Add a follow-up requirement | Context preservation |
| 5 | Compare products | Decision support |
| 6 | Add products to cart | Shopping workflow |
| 7 | Change quantities | Cart interaction |
| 8 | Open checkout preview | End-to-end prototype journey |

### Suggested demonstration narration

**Introduction**

"ShopCircle is a conversational smartphone shopping assistant. It helps users discover and compare products using natural-language requirements."

**Search**

"Instead of manually selecting filters, a user can describe their budget, specifications and preferences. Shoppie interprets the request and passes structured requirements to the recommendation engine."

**Recommendation logic**

"The system separates mandatory constraints from preferences. Mandatory requirements are enforced through deterministic filtering, and eligible products are ranked according to user preferences."

**Refinement**

"Users can continue the conversation to add or remove requirements without rebuilding their entire search."

**Shopping workflow**

"Users can browse products, compare up to three options, manage a cart and review a checkout preview."

**Engineering explanation**

"The architecture uses a local Llama model through Ollama for language interpretation and Python for deterministic recommendation logic. The automated tests cover the interpreter and recommendation engine."

**Closing**

"The goal is to make product discovery more conversational while keeping product selection grounded in structured catalogue data."

---

# 30. AI-Assisted Development Disclosure

AI-assisted development tools may support implementation, debugging, documentation and code review.

The important distinction is between using an AI tool as a development aid and delegating responsibility for the final implementation.

For this project, the final implementation should be reviewed and validated by the developer.

The technical decisions documented here include:

- Separating language interpretation from deterministic recommendation logic.
- Applying mandatory filters before preference ranking.
- Using a fallback parser for supported query patterns.
- Avoiding unnecessary vector infrastructure for structured catalogue data.
- Testing query interpretation and recommendation behaviour.
- Clearly distinguishing a checkout preview from real payment processing.

**Disclosure note:** List the AI tools actually used during development and the specific tasks they supported when completing the challenge submission. Do not claim a tool was used if it was not.

---

# 31. Challenge Submission Notes

## Submission contents

The project submission should include:

- Private GitHub repository or permitted ZIP archive.
- Source code.
- README documentation.
- Automated test results.
- Evaluation notes.
- Approximate development time.
- Demonstration video within the challenge's three-minute limit.

## Repository and data handling

The repository is private.

The assignment-provided catalogue workbook is excluded from version control.

The README documents how an authorised local copy is added for execution.

## Approximate development time

Record the actual development time spent on the implementation before submitting.

Do not substitute an estimated or invented number for tracked time.

## Evaluation transparency

The documented test results reflect the latest recorded local run.

The project does not claim:

- Complete test coverage.
- Production-scale performance.
- Live merchant integration.
- Real payment processing.
- Production deployment.
- Verified multi-user concurrency.

The prototype is evaluated as a working conversational shopping experience with an explicit recommendation methodology, implementation structure, tests and documented engineering trade-offs.

---

# 32. Author

<div align="center">

## Zaiba Muskan

**Aspiring Data & AI Engineer**

Interested in building practical applications that combine data processing, AI systems and user-focused software engineering.

<br/>

[![GitHub](https://img.shields.io/badge/GitHub-zmuskan-181717?style=for-the-badge&logo=github)](https://github.com/zmuskan)

<br/>

**SHOPCIRCLE**

### DISCOVER · COMPARE · SHOP TOGETHER

<sub>Built with Python, Streamlit and local AI inference.</sub>

</div>

---

<div align="center">

**Thank you for exploring ShopCircle.**

</div>