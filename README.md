# LLMOps Assignment 3: Deploying and Operating an LLM Service

This assignment builds on PromptOps and ModelOps by turning a lightweight Hugging Face model into a small, testable inference service.

## Objective

You will practice the operational lifecycle:

```text
Model -> Inference Application -> API -> Testing -> Container -> Health/Metrics
```

The goal is an understandable local service, not a production-scale platform. The instructor-selected model is configured as `sshleifer/tiny-gpt2` in `src/config.py`.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
make install
```

## Test-Driven Workflow

The starter repository contains real tests and incomplete functions marked `# TODO: STUDENT IMPLEMENT`. Run the tests first; they should fail meaningfully before the TODOs are completed.

```bash
make test
```

For each failure, find the related TODO, ask GitHub Copilot for help, implement and review the change, and run the tests again. Model tests use fakes so ordinary unit tests do not download or execute the Hugging Face model.

## Commands

```bash
make install
make test
make lint
make check
make run
make build
```

Run `make check` and `make build` before submitting. The Docker image can be started with:

```bash
docker run -p 8000:8000 llmops-assignment-3
```

## Local API Checks

With `make run` running in another terminal:

```bash
curl http://localhost:8000/health
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"text":"The database connection is failing."}'
curl http://localhost:8000/metrics
```

## Assignment Tasks

Complete the TODOs in configuration, model loading and inference, service validation, FastAPI endpoints, request handling, and metrics. Load the model once at application lifetime rather than once per request. Keep model logic in `src/model.py`, application behavior in `src/service.py`, and HTTP concerns in `src/api.py`.

## Operational Analysis

1. Why should the model be loaded once rather than for every request?

Loading reads the weights from disk and builds the graph, which costs seconds
and a full copy of the model in memory. Doing that per request would add that
cost to every call's latency and multiply memory use by the number of requests
in flight. The service loads it once in the FastAPI lifespan handler and caches
it in `src/model.py`, so a request pays only for inference.

2. Why is a health endpoint useful?

It gives the platform a cheap, dependency-free way to ask whether this instance
should receive traffic. A load balancer removes an instance that stops
answering, and an orchestrator restarts a container that fails its probe,
without anyone watching logs. It also separates "the process is listening" from
"the process is working", which is the first thing to check during an incident.

3. What should happen when inference fails?

The caller should get a predictable error rather than a stack trace, and the
service should stay up. Invalid input is the caller's problem and returns 400;
anything unexpected returns 500 with a fixed message while the real exception
goes to the logs. The request and its latency are still recorded, so failures
show up in the metrics instead of disappearing.

4. Why should application logic be separated from the API layer?

`src/service.py` validates input and builds the response, so it can be tested
without starting an HTTP server and reused from a batch job or CLI. `src/api.py`
only translates between HTTP and those functions, turning exceptions into status
codes. Mixing the two would mean every logic test needs a request object, and a
change to the transport would touch the inference code.

5. What metrics would you monitor in a real production LLM service?

Request rate and error rate split by status code; latency percentiles (p50, p95,
p99) rather than an average, since the tail is what users notice; tokens in and
out per request, which drives both cost and latency; queue depth, concurrency
and timeout counts; memory and GPU utilization; and model version, so a
regression can be tied to a deployment. Output-quality signals such as refusal
or empty-response rates matter too.

6. What limitations does this simple service have?

Metrics live in process memory, so they reset on restart and are not aggregated
across replicas, and the average hides the latency tail. There is no
authentication, rate limiting or request quota beyond a length check, and no
tracing, structured logging or persistence. Inference is one request at a time
with no batching, so throughput is bounded by the thread pool. Finally,
`sshleifer/tiny-gpt2` is a tiny test checkpoint, so the responses themselves
carry no useful meaning; the point of the exercise is the operational shape of
the service, not its answers.

## Copilot Policy

GitHub Copilot may help with FastAPI, Pydantic, mocking, error handling, Docker, debugging, and Ruff. You remain responsible for understanding, reviewing, and testing the generated code.
