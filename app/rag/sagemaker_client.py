import json

from app.core.aws import get_sagemaker_runtime
from app.core.config import get_settings


def call_model(prompt: str) -> str:
    settings = get_settings()
    if settings.env == "local":
        return (
            "Merchant appears risky due to elevated chargeback rate and cross-border small-value patterns. "
            "Ensure adherence to PCI DSS 3.2 and follow internal AML playbook section 5."
        )

    sm_runtime = get_sagemaker_runtime()
    body = json.dumps(
        {
            "inputs": prompt,
            "parameters": {
                "temperature": 0.2,
                "max_new_tokens": 256,
            },
        }
    )
    response = sm_runtime.invoke_endpoint(
        EndpointName=settings.sagemaker_endpoint_name,
        ContentType="application/json",
        Body=body,
    )
    payload = response["Body"].read().decode("utf-8")
    try:
        parsed = json.loads(payload)
        # Adjust parsing based on your model output structure
        if isinstance(parsed, dict) and "generated_text" in parsed:
            return parsed["generated_text"]
        if isinstance(parsed, list) and parsed and isinstance(parsed[0], dict) and "generated_text" in parsed[0]:
            return parsed[0]["generated_text"]
    except json.JSONDecodeError:
        pass
    return payload
