# RAG App Monitoring Metrics

## Application Metrics Endpoint

The FastAPI RAG Query Service exposes Prometheus metrics at:

```text
/metrics
```

Example Kubernetes service target:

```text
http://query.rag-app.svc.cluster.local:8000/metrics
```

Prometheus should scrape this endpoint using a `ServiceMonitor` or scrape configuration.

---

## Metric Summary

| Metric Name | Type | Description |
|---|---|---|
| `rag_query_requests_total` | Counter | Total number of `/query` requests received by the RAG app. |
| `rag_query_errors_total` | Counter | Total number of failed `/query` requests. |
| `rag_query_duration_seconds` | Histogram | Time taken by the RAG app to answer user queries. |
| `rag_questions_captured_total` | Counter | Total number of user questions captured by the app. |
| `rag_question_length_chars` | Histogram | Length of user questions in characters. |
| `rag_last_query_duration_seconds` | Gauge | Duration of the most recent successful query request. |
| `rag_retrieved_docs_count` | Histogram | Number of documents retrieved from the vector database per query. |

---

## 1. Total Query Requests

### PromQL

```promql
rag_query_requests_total
```

### Description

Shows the total number of requests received by the `/query` endpoint.

### Recommended Grafana Panel

```text
Stat
```

### Unit

```text
requests
```

---

## 2. Query Requests Per Second

### PromQL

```promql
rate(rag_query_requests_total[5m])
```

### Description

Shows the average number of query requests per second over the last 5 minutes.

### Recommended Grafana Panel

```text
Time series
```

### Unit

```text
requests/second
```

---

## 3. Query Requests Per Minute

### PromQL

```promql
rate(rag_query_requests_total[5m]) * 60
```

### Description

Shows the average number of query requests per minute over the last 5 minutes.

This is useful for demo dashboards because it clearly shows traffic increasing when users send questions.

### Recommended Grafana Panel

```text
Time series
```

### Unit

```text
requests/minute
```

---

## 4. Total Query Errors

### PromQL

```promql
rag_query_errors_total
```

### Description

Shows the total number of errors that occurred while processing `/query` requests.

### Recommended Grafana Panel

```text
Stat
```

### Unit

```text
errors
```

---

## 5. Query Error Rate

### PromQL

```promql
rate(rag_query_errors_total[5m])
```

### Description

Shows the average number of query errors per second over the last 5 minutes.

### Recommended Grafana Panel

```text
Time series
```

### Unit

```text
errors/second
```

---

## 6. Query Error Percentage

### PromQL

```promql
(
  rate(rag_query_errors_total[5m])
  /
  rate(rag_query_requests_total[5m])
) * 100
```

### Description

Shows what percentage of query requests are failing.

### Recommended Grafana Panel

```text
Gauge or Stat
```

### Unit

```text
percent
```

### Suggested Thresholds

| Range | Status |
|---|---|
| `0% - 1%` | Healthy |
| `1% - 5%` | Warning |
| `> 5%` | Critical |

---

## 7. Average Query Response Time

### PromQL

```promql
rate(rag_query_duration_seconds_sum[5m])
/
rate(rag_query_duration_seconds_count[5m])
```

### Description

Shows the average time taken by the RAG app to answer a query over the last 5 minutes.

This includes the time taken for vector search, context preparation, OpenAI API response, and final answer generation.

### Recommended Grafana Panel

```text
Time series
```

### Unit

```text
seconds
```

---

## 8. P95 Query Response Time

### PromQL

```promql
histogram_quantile(
  0.95,
  rate(rag_query_duration_seconds_bucket[5m])
)
```

### Description

Shows the 95th percentile query response time.

This means 95% of requests were completed within this duration.

### Recommended Grafana Panel

```text
Time series
```

### Unit

```text
seconds
```

---

## 9. P99 Query Response Time

### PromQL

```promql
histogram_quantile(
  0.99,
  rate(rag_query_duration_seconds_bucket[5m])
)
```

### Description

Shows the 99th percentile query response time.

This is useful for identifying slow outlier requests.

### Recommended Grafana Panel

```text
Time series
```

### Unit

```text
seconds
```

---

## 10. Last Query Duration

### PromQL

```promql
rag_last_query_duration_seconds
```

### Description

Shows how long the most recent successful query took.

### Recommended Grafana Panel

```text
Stat or Gauge
```

### Unit

```text
seconds
```

---

## 11. Total Questions Captured

### PromQL

```promql
rag_questions_captured_total
```

### Description

Shows the total number of user questions captured by the application.

This metric counts questions but does not store the actual question text in Prometheus.

### Recommended Grafana Panel

```text
Stat
```

### Unit

```text
questions
```

---

## 12. Question Capture Rate

### PromQL

```promql
rate(rag_questions_captured_total[5m])
```

### Description

Shows the average number of questions captured per second over the last 5 minutes.

### Recommended Grafana Panel

```text
Time series
```

### Unit

```text
questions/second
```

---

## 13. Average Question Length

### PromQL

```promql
rate(rag_question_length_chars_sum[5m])
/
rate(rag_question_length_chars_count[5m])
```

### Description

Shows the average length of user questions in characters.

This can help understand whether users are asking short keyword-style questions or detailed questions.

### Recommended Grafana Panel

```text
Time series or Gauge
```

### Unit

```text
characters
```

---

## 14. P95 Question Length

### PromQL

```promql
histogram_quantile(
  0.95,
  rate(rag_question_length_chars_bucket[5m])
)
```

### Description

Shows the 95th percentile question length.

This means 95% of questions are shorter than or equal to this value.

### Recommended Grafana Panel

```text
Time series
```

### Unit

```text
characters
```

---

## 15. Average Retrieved Documents

### PromQL

```promql
rate(rag_retrieved_docs_count_sum[5m])
/
rate(rag_retrieved_docs_count_count[5m])
```

### Description

Shows the average number of documents retrieved from the vector database per query.

For a RAG application, this indicates how much context is being pulled from Qdrant for each user question.

### Recommended Grafana Panel

```text
Stat or Gauge
```

### Unit

```text
documents
```

---

## 16. P95 Retrieved Documents

### PromQL

```promql
histogram_quantile(
  0.95,
  rate(rag_retrieved_docs_count_bucket[5m])
)
```

### Description

Shows the 95th percentile number of retrieved documents.

This helps identify whether the retriever is usually returning a small or large amount of context.

### Recommended Grafana Panel

```text
Time series
```

### Unit

```text
documents
```

---

## 17. RAG App Target Status

### PromQL

```promql
up{namespace="rag-app"}
```

### Description

Shows whether Prometheus can successfully scrape the RAG app target.

| Value | Meaning |
|---|---|
| `1` | Target is up |
| `0` | Target is down |

### Recommended Grafana Panel

```text
Stat
```

### Unit

```text
none
```

### Suggested Value Mapping

| Value | Display |
|---|---|
| `1` | UP |
| `0` | DOWN |

---

## 18. Query Rate by Pod

### PromQL

```promql
sum by (pod) (
  rate(rag_query_requests_total{namespace="rag-app"}[5m])
)
```

### Description

Shows query request rate grouped by pod.

This is useful when the query service has multiple replicas.

### Recommended Grafana Panel

```text
Time series
```

### Unit

```text
requests/second
```

---

## 19. Total Requests by Pod

### PromQL

```promql
sum by (pod) (
  rag_query_requests_total{namespace="rag-app"}
)
```

### Description

Shows total requests handled by each pod.

This helps verify whether traffic is being distributed across replicas.

### Recommended Grafana Panel

```text
Bar chart or Table
```

### Unit

```text
requests
```

---

## Recommended Grafana Dashboard Layout

## Row 1: Application Overview

| Panel Title | Panel Type | Query |
|---|---|---|
| RAG App Status | Stat | `up{namespace="rag-app"}` |
| Total Queries | Stat | `rag_query_requests_total` |
| Questions Captured | Stat | `rag_questions_captured_total` |
| Total Errors | Stat | `rag_query_errors_total` |

---

## Row 2: Traffic

| Panel Title | Panel Type | Query |
|---|---|---|
| Queries Per Minute | Time series | `rate(rag_query_requests_total[5m]) * 60` |
| Query Rate by Pod | Time series | `sum by (pod) (rate(rag_query_requests_total{namespace="rag-app"}[5m]))` |

---

## Row 3: Latency

| Panel Title | Panel Type | Query |
|---|---|---|
| Average Query Response Time | Time series | `rate(rag_query_duration_seconds_sum[5m]) / rate(rag_query_duration_seconds_count[5m])` |
| P95 Query Response Time | Time series | `histogram_quantile(0.95, rate(rag_query_duration_seconds_bucket[5m]))` |
| P99 Query Response Time | Time series | `histogram_quantile(0.99, rate(rag_query_duration_seconds_bucket[5m]))` |

---

## Row 4: Reliability

| Panel Title | Panel Type | Query |
|---|---|---|
| Query Error Percentage | Gauge | `(rate(rag_query_errors_total[5m]) / rate(rag_query_requests_total[5m])) * 100` |
| Query Error Rate | Time series | `rate(rag_query_errors_total[5m])` |

---

## Row 5: RAG-Specific Metrics

| Panel Title | Panel Type | Query |
|---|---|---|
| Average Retrieved Documents | Gauge | `rate(rag_retrieved_docs_count_sum[5m]) / rate(rag_retrieved_docs_count_count[5m])` |
| P95 Retrieved Documents | Time series | `histogram_quantile(0.95, rate(rag_retrieved_docs_count_bucket[5m]))` |
| Average Question Length | Time series | `rate(rag_question_length_chars_sum[5m]) / rate(rag_question_length_chars_count[5m])` |
| P95 Question Length | Time series | `histogram_quantile(0.95, rate(rag_question_length_chars_bucket[5m]))` |

---
