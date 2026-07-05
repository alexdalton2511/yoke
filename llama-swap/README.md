# Running local models

The Yoke workspace contains a `docker-compose.yml` file that can be used to run local models for testing and development purposes. The [llama-swap](https://github.com/mostlygeek/llama-swap) project is used to run the models in a Docker container and hot-swap the models in memory without restarting the container.

## Configuring the models

`llama-swap` uses `./config.yaml` to configure the models to be loaded. `./config.yaml` is mounted as a volume via `./docker-compose.yml` so you can edit the file and restart the container to load new models.

## Warming the model cache

Install the [HuggingFace CLI](https://huggingface.co/docs/huggingface_hub/en/guides/cli).

**Recommended**: Create a HuggingFace account and authenticate to avoid rate limits and limited download speeds.
```bash
hf auth login
```

Run the following command, targeting your desired model, to warm the cache.

```bash
hf download unsloth/Qwen3.6-35B-A3B-GGUF --include "*Q4_K_M*"
hf download unsloth/Qwen3.6-35B-A3B-GGUF --include "*Q4_K_M*"
```

## Running the container

To run the local models, use the following command:

```bash
docker-compose up -d
```

This will start the `llama-swap` container and make the models available for testing and development.

## Adding the models to VSCode Copilot Chat

Open the Language Models JSON (`CMD` + `Shift` + `P` → "Chat: Open Language Models (JSON)") and add the following configuration:

```json
[
    {
        "name": "Local",
        "vendor": "customendpoint",
        "apiType": "chat-completions",
        "models": [
            {
                "id": "qwen3.6",
                "name": "Qwen3.6 35B A3B",
                "url": "http://localhost:8080/v1/chat/completions",
                "toolCalling": true,
                "vision": false,
                "maxInputTokens": 115000,
                "maxOutputTokens": 16000
            }
        ]
    }
]
```