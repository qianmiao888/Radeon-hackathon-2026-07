# Competition Scorecard

## Official Scoring Structure

Total: 100 points

### 1. Functional Completeness and Application Value — 80 Points

#### Complete Input-Processing-Output Workflow — 40 Points

Evidence required:

- the user can provide a valid input;
- the system performs a visible sequence of processing steps;
- at least one key inference process runs locally;
- the system produces a usable output;
- invalid input and inference failures are handled;
- the output can be viewed and downloaded;
- the workflow can be reproduced from the README.

Questions:

- Is the workflow complete from beginning to end?
- Does every processing step contribute to the final result?
- Can a judge understand the workflow without reading the source code?
- Can the tool recover from common errors?
- Is the output directly usable?

#### Innovation and Fun of the Creative Scenario — 20 Points

Evidence required:

- a clearly defined creation mechanism;
- a meaningful difference from a generic text-to-image or image-to-image interface;
- visually memorable results;
- multiple examples showing the concept;
- a demonstration that can be understood within one minute.

Questions:

- What is new about the workflow rather than only the model?
- Why would a judge remember this project?
- Is the creative interaction enjoyable or surprising?
- Does the project avoid becoming a collection of unrelated features?

#### Practical Application and Social Value — 20 Points

Evidence required:

- a specific target user;
- a recurring real-world task;
- a credible explanation of time, cost, privacy, accessibility, or skill benefits;
- at least one realistic usage example;
- outputs that can be used outside the demo.

Questions:

- Who will use this?
- What existing difficulty does it reduce?
- Is the value measurable or observable?
- Does local processing provide privacy, reliability, or cost advantages?
- Is the claimed social value natural rather than artificially added?

### 2. Performance on AMD Radeon GPU — 20 Points

#### Clear, Stable, and Diverse Outputs — 20 Points

Evidence required:

- the key inference process runs on an AMD Radeon GPU;
- ROCm is used;
- the GPU model, ROCm version, PyTorch version, and environment are recorded;
- multiple inputs are tested;
- multiple outputs are produced;
- outputs are clear;
- repeated execution is stable;
- diversity is demonstrated through meaningful variation rather than only random seeds.

Questions:

- Can the system run repeatedly without crashing?
- Are outputs visually clear?
- Does the system work with more than one test input?
- Are different output modes meaningfully different?
- Can the execution environment be reproduced?
- Does the demonstration video visibly prove AMD Radeon GPU execution?

## Project Evaluation Template

Use this table when comparing candidate directions:

| Candidate Direction | Workflow /40 | Innovation /20 | Value /20 | Radeon Output /20 | Completion Risk | Total |
|---|---:|---:|---:|---:|---|---:|
| Candidate A | TBD | TBD | TBD | TBD | TBD | TBD |
| Candidate B | TBD | TBD | TBD | TBD | TBD | TBD |
| Candidate C | TBD | TBD | TBD | TBD | TBD | TBD |

## Minimum Submission Evidence

Before final submission, confirm that the repository contains:

- project introduction PDF;
- complete source code;
- README with environment setup, dependencies, and startup instructions;
- 3–5 minute demonstration video;
- proof of actual execution on an AMD Radeon GPU;
- ROCm adaptation explanation;
- PPT or poster;
- clear, stable, and diverse output examples;
- final Pull Request following the official naming requirement.

## Current Gate

Do not begin full implementation until:

1. a project direction has been compared against alternatives;
2. a complete MVP workflow has been defined;
3. the key local inference process has been identified;
4. likely ROCm compatibility risks have been documented;
5. the expected demonstration output has been specified.
