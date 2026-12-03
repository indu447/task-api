| Method | Path | Parameters | Found in |
|---|---|---|---|
| GET | `/` | Host (header), User-Agent (header), Accept (header) | code + traffic |
| POST | `/login` | X-API-Key (header), Host (header), User-Agent (header), Accept (header), Content-Length (header), Content-Type (header) | code + traffic |
| GET | `/tasks` | done (query), limit (query), Host (header), User-Agent (header), Accept (header) | code + traffic |
| POST | `/tasks` | Host (header), User-Agent (header), Accept (header), Content-Type (header), Content-Length (header) | code + traffic |
| DELETE | `/tasks/{task_id}` | task_id (path), Host (header), User-Agent (header), Accept (header) | code + traffic |
| GET | `/tasks/{task_id}` | task_id (path), Host (header), User-Agent (header), Accept (header) | code + traffic |
| PUT | `/tasks/{task_id}` | task_id (path), Host (header), User-Agent (header), Accept (header), Content-Type (header), Content-Length (header) | code + traffic |
