| Endpoint | Protocol | Params |
| -------- | -------- | ------ |
| `GET /` | http | - |
| `GET /tasks` | http | `done (query)` `limit (query)`  |
| `POST /tasks` | http | `title (json)` `done (json)`  |
| `GET /tasks/<int:task_id>` | http | `task_id (path)`  |
| `PUT /tasks/<int:task_id>` | http | `title (json)` `done (json)` `task_id (path)`  |
| `DELETE /tasks/<int:task_id>` | http | `task_id (path)`  |
| `POST /login` | http | `username (form)` `password (form)` `X-API-Key (header)`  |
