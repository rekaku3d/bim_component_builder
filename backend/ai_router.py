import base64
import litellm

SYSTEM_PROMPT = """
You are an expert BIM parametric CAD programmer using the Python `build123d` library.
Generate ONLY valid, executable Python code. No markdown fences, no explanations.

Rules:
1. Always import from `build123d` (`from build123d import *`).
2. Use millimeters (mm) for all dimensions.
3. Orient the model so Z+ is UP, Y+ is FRONT (away from wall for wall-mounted units), and the wall mounting face sits flush on the X-Z plane (Y = 0).
4. Assign the final solid or Compound to a global variable named `result_part`.
5. Keep geometry clean and manifold—use primitives (`Box`, `Cylinder`, `fillet`, `chamfer`) and boolean unions (`+`) or cuts (`-`). Do not add micro-details that bloat IFC tessellation.
"""

def generate_cad_script(
    provider_model: str,
    api_key: str,
    base_url: str | None,
    category: str,
    prompt: str,
    image_bytes: bytes | None = None,
    image_mime: str = "image/png"
) -> str:
    user_text = (
        f"Revit Family Category: {category}\n"
        f"User Geometry & Dimension Instructions: {prompt}\n"
        "Write the build123d Python script assigning the final geometry to `result_part`."
    )

    content = [{"type": "text", "text": user_text}]
    if image_bytes:
        b64 = base64.b64encode(image_bytes).decode("utf-8")
        content.append({
            "type": "image_url",
            "image_url": {"url": f"data:{image_mime};base64,{b64}"}
        })

    kwargs = {
        "model": provider_model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": content}
        ],
        "temperature": 0.1,
    }
    if api_key:
        kwargs["api_key"] = api_key
    if base_url:
        kwargs["base_url"] = base_url

    response = litellm.completion(**kwargs)
    raw = response.choices[0].message.content.strip()
    
    # Strip accidental markdown fences
    if raw.startswith("```"):
        raw = "\n".join(raw.split("\n")[1:])
    if raw.endswith("```"):
        raw = "\n".join(raw.split("\n")[:-1])
    return raw.strip()