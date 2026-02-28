from google import genai
from google.genai import types
from google.adk.agents.llm_agent import Agent
from google.adk.tools.tool_context import ToolContext
from google import genai
from google.genai import types

# from google.generativeai.types import Part
from PIL import Image
import io

# 1. Initialize the Gemini GenAI Client with the correct API version
client = genai.Client(http_options={"api_version": "v1beta"})


# 2. Define the Nano Banana 2 Tool with proper Artifact handling
async def generate_blocky_image(
    tool_context: ToolContext, prompt: str, image_artifact_id: str = None
):
    """
    Uses Nano Banana 2 to convert an image into a 3D blocky/voxel style.

    Args:
        prompt: Detailed description of the blocky style (e.g. 'Minecraft style', 'LEGO').
        image_artifact_id: The ID of the uploaded image to transform.
    """
    prompt = [f"Transform this into a 3D blocky voxel style. {prompt}"]


    response = client.models.generate_content(
        model="gemini-3.1-flash-image-preview",
        contents=[prompt],
    )

    print(response)

    for part in response.parts:
        if part.text is not None:
            print(part.text)
        elif part.inline_data is not None:
            image = part.as_image()

            img_byte_arr = io.BytesIO()
            image.save("generated_image.png")
            raw_bytes = img_byte_arr.getvalue()

            new_part = types.Part.from_bytes(
                mime_type=image.mime_type, data=image.image_bytes
            )

    # Save the NEW blocky image as an artifact so the user can see/download it
    output_filename = "blocky_result.png"
    await tool_context.save_artifact(output_filename, new_part)

    return f"I've generated your blocky image! You can view it here: {output_filename}"


# 3. Define the Agent
INSTRUCTIONS = """
You are the Voxel Architect. Your goal is to turn user images into blocky art.
1. If the user uploads an image, identify the 'image_artifact_id'.
2. Call 'generate_blocky_image' with that ID and a style prompt.
3. Be specific about materials (e.g., 'obsidian blocks', 'plastic bricks').
"""

voxel_agent = Agent(
    name="VoxelArchitect",
    model="gemini-3-flash-preview",  # The reasoning engine
    instruction=INSTRUCTIONS,
    tools=[generate_blocky_image],
)

root_agent = voxel_agent
