# Configuration

`Config` in `src/langrover/config.py` is a dataclass. Field defaults call `os.getenv` when the class body is executed, which is the first import of the module. `app.py` calls `load_dotenv()` before that import, so a `.env` in the current working directory is visible. Run the process from the repository root.

`validate()` raises `ValueError` when `LLM_PROVIDER` is `openai` and `OPENAI_API_KEY` is empty. The main loop does not call `validate()`.

`app.py` uses `Config` for the banner, the action mode, the motor speed, and the loop length. `read_world_state` does not use `Config`. It calls `os.getenv` again for `USE_REAL_SENSORS`, `USE_REAL_CAMERA`, `USE_REAL_VISION`, and `YOLO_MODEL`.

## Environment

| Variable | Default | Used by |
|----------|---------|---------|
| `LLM_PROVIDER` | `ollama` | `get_llm`. Accepted at runtime: `openai`, `ollama`. `hailo` is stored and then rejected. |
| `OPENAI_API_KEY` | empty | OpenAI provider. Model is `gpt-4o-mini`, temperature 0. |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama. `get_llm` GETs `/api/tags` and raises `ConnectionError` if that fails. |
| `OLLAMA_MODEL` | `qwen2.5:0.5b` | `ChatOllama`, temperature 0. `create_agent(..., ollama_model=)` overrides it. |
| `HAILO_DEVICE` | `hailo10h` | Stored only. |
| `HAILO_MODEL_PATH` | `/home/pi/models/tinyllama-1.1b.Q4_K_M.gguf` | Stored only. |
| `HAILO_CONTEXT_LENGTH` | `1024` | Stored only. |
| `HAILO_MAX_TOKENS` | `100` | Stored only. |
| `HAILO_TEMPERATURE` | `0.7` | Stored only. |
| `USE_GPIO_ACTIONS` | `false` | Selects GPIO vs CLI actions. |
| `USE_REAL_SENSORS` | `false` | Selects ESP32 ultrasonics vs random distances. |
| `USE_REAL_CAMERA` | `false` | Selects Pi Camera 3 vs mock. |
| `USE_REAL_VISION` | `false` | Selects YOLO vs mock. |
| `YOLO_MODEL` | `nano` | `nano`, `small`, `medium`, `large`, `xlarge`. |
| `ESP32_SERIAL_PORT` | `/dev/ttyACM0` | Stored only. Motor and sensor code use their own default port. |
| `ESP32_BAUDRATE` | `115200` | Stored only. Hardware classes default to 115200 themselves. |
| `DEFAULT_MOTOR_SPEED` | `70` | Passed into `GPIORobotActions`. |
| `VERBOSE` | `true` | Stored only. The cycle always prints. |
| `DECISION_CYCLE_DELAY` | `1` | Seconds between cycles. Attribute name: `DECISION_CYCLE_DELAY_SECONDS`. |
| `SIMULATION_STEPS` | `10` | Number of cycles. |

Integer and float fields are parsed at import. A non-numeric value raises `ValueError` while importing `Config`.

## Constants not read from the environment

- `MIN_SAFE_DISTANCE_CM` = 30. The motion check and the system prompt read this field. Front under it blocks forward.
- `CRITICAL_DISTANCE_CM` = 25. The motion check and the system prompt read this field. A side under it blocks a turn toward that side.
- `MAX_FORWARD_DISTANCE_CM` = 100. Unread. The forward tool clamp is the literal 10–100.
- `MAX_TURN_DEGREES` = 90. Unread. The turn tool clamp is the literal 15–90.

## LLM factory

`get_llm` (`src/langrover/models/llm.py`) returns `ChatOpenAI` or `ChatOllama`. Any other provider string, including `hailo`, raises `ValueError`. Both returned models support `bind_tools`.
