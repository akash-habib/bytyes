"""Story generation prompts."""


def build_story_prompt(age: int, direction: str) -> str:
    """Build a comprehensive story generation prompt.
    
    Args:
        age: Target age of the child
        direction: Story theme or direction
        
    Returns:
        Formatted prompt for Gemini API
    """
    return f"""Create a children's story template in JSON format.

REQUIREMENTS:
- Target Age: {age} years old
- Theme/Direction: {direction}
- Length: Exactly 8-10 pages
- Format: Valid JSON array only (no markdown, no additional text)

RULES:
1. Use {{{{CHILD_NAME}}}} as a placeholder for the child's name throughout the story
2. Each page must be age-appropriate and engaging
3. Language should match the reading level of a {age}-year-old
4. Story should be positive, educational, and imaginative
5. Include moral lessons or values appropriate for the age

OUTPUT FORMAT (JSON):
[
  {{
    "page_number": 1,
    "text": "Story text for page 1 (2-3 sentences, include {{{{CHILD_NAME}}}} placeholder)",
    "illustration_prompt": "Detailed scene description for illustration"
  }},
  ...
]

IMPORTANT:
- Each page text: 2-3 short sentences maximum
- Include {{{{CHILD_NAME}}}} naturally in the story
- Illustration prompts should be detailed and consistent
- Output ONLY the JSON array, nothing else
- Ensure proper JSON formatting with escaped quotes if needed"""


def build_character_prompt(child_photo_context: str = "child photo") -> str:
    """Build a character generation prompt.
    
    Args:
        child_photo_context: Description of the photo context
        
    Returns:
        Formatted prompt for character image generation
    """
    return f"""Create a full-body cartoon character based on the {child_photo_context}.

STYLE REQUIREMENTS:
- Disney/Pixar inspired 3D cartoon style
- Friendly, warm, and approachable appearance
- Soft, vibrant colors
- Child-safe and age-appropriate
- Full body character in a standing pose

CHARACTERISTICS:
- Big, expressive eyes with sparkle
- Friendly smile
- Simplified, cute features
- Proportions appropriate for a children's book character
- Clean, soft edges

BACKGROUND:
- Plain white or transparent background
- No additional elements or distractions
- Focus entirely on the character

OUTPUT:
- High-quality illustration suitable for a children's book
- Consistent style that can be reused across multiple scenes"""


def build_illustration_prompt(scene: str, style_consistency: str = "same character style") -> str:
    """Build an illustration generation prompt.
    
    Args:
        scene: Scene description from story page
        style_consistency: Style consistency instruction
        
    Returns:
        Formatted prompt for scene illustration
    """
    return f"""Create a children's storybook illustration for the following scene.

SCENE: {scene}

STYLE REQUIREMENTS:
- Children's book illustration style
- Disney/Pixar inspired aesthetic
- Soft, warm colors with good contrast
- {style_consistency}
- Age-appropriate and child-friendly

COMPOSITION:
- Clear focal point on the main character/action
- Simple, uncluttered background
- Depth and perspective appropriate for children
- Engaging and dynamic composition

TECHNICAL:
- High-quality, detailed illustration
- Consistent lighting and color palette
- Suitable for printing in a physical book
- Landscape orientation preferred

TONE:
- Warm, inviting, and positive
- Matches the story's mood and theme
- Encourages imagination and wonder"""


def build_customize_prompt(template_text: str, child_name: str) -> str:
    """Build a text customization prompt (fallback if needed).
    
    Args:
        template_text: Original template text
        child_name: Child's name for replacement
        
    Returns:
        Customization instruction (though we handle this in code)
    """
    return f"Replace all instances of {{{{CHILD_NAME}}}} with '{child_name}' in: {template_text}"
