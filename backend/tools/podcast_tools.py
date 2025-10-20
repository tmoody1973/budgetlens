"""
Podcast generation tools for the Podcast Generator Agent.

Handles script generation, audio synthesis with ElevenLabs, and podcast storage.
"""

import os
from typing import Dict, List, Any, Optional
from google.adk.tools import ToolContext
import requests


# ElevenLabs API configuration
ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")
ELEVENLABS_BASE_URL = "https://api.elevenlabs.io/v1"


def analyze_budget_for_stories(
    tool_context: ToolContext,
    budget_id: str,
    focus_areas: Optional[List[str]] = None
) -> Dict[str, Any]:
    """
    Analyze budget document to find compelling narratives and story angles.

    Args:
        budget_id: UUID of the budget document
        focus_areas: Optional list of departments or topics to focus on

    Returns:
        Dict containing story ideas, key findings, and interesting data points
    """
    try:
        from tools.budget_tools import get_supabase_client
        supabase = get_supabase_client()

        # Get budget metadata
        budget_result = supabase.table("budgets").select("*").eq("id", budget_id).execute()

        if not budget_result.data:
            return {
                "success": False,
                "error": "Budget not found"
            }

        budget = budget_result.data[0]

        # Search for interesting patterns in chunks
        stories = []

        # Query for department spending patterns
        if focus_areas:
            for area in focus_areas:
                chunks_result = supabase.table("budget_chunks").select(
                    "content, department, page_number"
                ).eq("budget_id", budget_id).ilike("content", f"%{area}%").limit(5).execute()

                if chunks_result.data:
                    stories.append({
                        "topic": area,
                        "findings": [c["content"][:200] for c in chunks_result.data],
                        "pages": [c["page_number"] for c in chunks_result.data]
                    })
        else:
            # General interesting findings
            all_chunks = supabase.table("budget_chunks").select(
                "content, department, page_number"
            ).eq("budget_id", budget_id).limit(20).execute()

            # Extract departments and amounts
            departments = {}
            for chunk in all_chunks.data:
                dept = chunk.get("department")
                if dept and dept not in departments:
                    departments[dept] = {
                        "content": chunk["content"][:200],
                        "page": chunk["page_number"]
                    }

            stories.append({
                "topic": "Department Overview",
                "findings": list(departments.keys()),
                "details": departments
            })

        return {
            "success": True,
            "jurisdiction": budget["jurisdiction"],
            "year": budget["year"],
            "total_budget": budget["total_amount"],
            "stories": stories,
            "suggested_angles": [
                "Budget priorities and allocation patterns",
                "Year-over-year changes and trends",
                "Impact on community services",
                "Comparison to similar jurisdictions"
            ]
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "message": f"Error analyzing budget for stories: {str(e)}"
        }


def generate_podcast_script(
    tool_context: ToolContext,
    topic: str,
    story_data: Dict[str, Any],
    length_minutes: int = 10,
    style: str = "conversational"
) -> Dict[str, Any]:
    """
    Generate a two-host podcast script about the budget topic.

    Args:
        topic: Main topic/angle for the podcast
        story_data: Data from analyze_budget_for_stories
        length_minutes: Target length (5, 10, or 15 minutes)
        style: Podcast style ("conversational", "educational", "investigative")

    Returns:
        Dict containing script segments with speaker assignments
    """
    try:
        from google import genai

        client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

        # Calculate approximate word count (150 words per minute)
        target_words = length_minutes * 150

        # Build prompt based on style
        style_instructions = {
            "conversational": "Create a friendly, engaging dialogue between two hosts discussing the budget in an accessible way. Use 'we' and 'you' to connect with listeners.",
            "educational": "Structure as an informative discussion with clear explanations of budget concepts. One host asks questions while the other provides expert insights.",
            "investigative": "Present as an analytical deep-dive with the hosts examining budget details and raising important questions about spending priorities."
        }

        prompt = f"""
Generate a {length_minutes}-minute podcast script (approximately {target_words} words) about this budget topic.

TOPIC: {topic}

DATA:
- Jurisdiction: {story_data.get('jurisdiction', 'Unknown')}
- Year: {story_data.get('year', 'Unknown')}
- Total Budget: ${story_data.get('total_budget', 0):,.0f}

STORY ANGLES:
{chr(10).join([f"- {angle}" for angle in story_data.get('suggested_angles', [])])}

STYLE: {style_instructions.get(style, style_instructions['conversational'])}

SCRIPT FORMAT:
Create a dialogue between two hosts:
- Host 1 (Alex): Curious, asks good questions, represents the listener
- Host 2 (Jordan): Knowledgeable, explains concepts clearly, provides insights

REQUIREMENTS:
- Start with an engaging hook that makes listeners care
- Break down complex numbers into relatable comparisons
- Include specific data points and examples
- End with key takeaways and a call-to-action
- Natural conversation flow with back-and-forth
- Approximately {target_words} words total

OUTPUT FORMAT:
Return JSON with segments array:
[
  {{"speaker": "Alex", "text": "..."}},
  {{"speaker": "Jordan", "text": "..."}}
]
"""

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )

        # Parse response - assuming it returns structured JSON
        script_text = response.text.strip()

        # Try to extract JSON if wrapped in markdown
        if "```json" in script_text:
            import json
            script_text = script_text.split("```json")[1].split("```")[0].strip()
            segments = json.loads(script_text)
        elif script_text.startswith("["):
            import json
            segments = json.loads(script_text)
        else:
            # Fallback: simple parsing
            segments = [
                {"speaker": "Alex", "text": script_text[:len(script_text)//2]},
                {"speaker": "Jordan", "text": script_text[len(script_text)//2:]}
            ]

        # Calculate actual word count
        total_words = sum(len(seg["text"].split()) for seg in segments)
        estimated_duration = total_words / 150  # 150 words per minute

        return {
            "success": True,
            "segments": segments,
            "word_count": total_words,
            "estimated_duration_minutes": round(estimated_duration, 1),
            "hosts": ["Alex", "Jordan"]
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "message": f"Error generating podcast script: {str(e)}"
        }


def generate_audio_with_elevenlabs(
    tool_context: ToolContext,
    segments: List[Dict[str, Any]],
    voice_settings: Optional[Dict[str, str]] = None
) -> Dict[str, Any]:
    """
    Generate audio using ElevenLabs Text-to-Dialogue API for natural podcast conversation.

    Args:
        segments: List of script segments with speaker and text
        voice_settings: Optional voice IDs for each speaker

    Returns:
        Dict containing audio file data
    """
    try:
        if not ELEVENLABS_API_KEY:
            return {
                "success": False,
                "error": "ELEVENLABS_API_KEY not configured"
            }

        # Default voice IDs - using high-quality voices for podcast
        # These are real ElevenLabs voice IDs
        default_voices = {
            "Alex": "9BWtsMINqrJLrRacOk9x",  # Conversational female voice
            "Jordan": "IKne3meq5aSn9XLyUdCD"  # Conversational male voice
        }

        voices = voice_settings or default_voices

        # Prepare inputs for Text-to-Dialogue API
        dialogue_inputs = []

        for segment in segments:
            speaker = segment["speaker"]
            text = segment["text"]
            voice_id = voices.get(speaker, default_voices["Alex"])

            # Add emotion tags for more natural delivery
            # Text-to-Dialogue supports tags like [cheerfully], [thoughtfully], etc.
            dialogue_inputs.append({
                "text": text,
                "voice_id": voice_id
            })

        # Call ElevenLabs Text-to-Dialogue API
        url = f"{ELEVENLABS_BASE_URL}/text-to-dialogue/convert"

        headers = {
            "Accept": "audio/mpeg",
            "Content-Type": "application/json",
            "xi-api-key": ELEVENLABS_API_KEY
        }

        data = {
            "inputs": dialogue_inputs,
            "model_id": "eleven_v3",  # Eleven v3 required for text-to-dialogue
            "output_format": "mp3_44100_128"  # High quality 44.1kHz MP3
        }

        response = requests.post(url, json=data, headers=headers, timeout=120)

        if response.status_code == 200:
            # Calculate duration estimate
            total_words = sum(len(seg["text"].split()) for seg in segments)
            estimated_duration = (total_words / 150) * 60  # seconds

            return {
                "success": True,
                "audio_data": response.content,
                "estimated_duration_seconds": estimated_duration,
                "format": "mp3",
                "sample_rate": "44.1kHz",
                "segments_count": len(segments)
            }
        else:
            return {
                "success": False,
                "error": f"ElevenLabs API error: {response.status_code}",
                "message": response.text
            }

    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "message": f"Error generating audio: {str(e)}"
        }


def create_podcast_metadata(
    tool_context: ToolContext,
    title: str,
    description: str,
    script_segments: List[Dict[str, Any]],
    duration_seconds: float
) -> Dict[str, Any]:
    """
    Create metadata and chapter markers for the podcast.

    Args:
        title: Podcast episode title
        description: Episode description
        script_segments: Script segments with timestamps
        duration_seconds: Total duration in seconds

    Returns:
        Dict containing metadata and chapter information
    """
    try:
        # Generate chapter markers (roughly every 2 minutes or by natural breaks)
        chapters = []
        current_time = 0.0
        words_per_minute = 150

        # Group segments into chapters
        chapter_segments = []
        chapter_words = 0
        chapter_num = 1

        for segment in script_segments:
            words = len(segment["text"].split())
            segment_duration = (words / words_per_minute) * 60

            chapter_segments.append(segment)
            chapter_words += words

            # Create chapter every ~2 minutes (300 words)
            if chapter_words >= 300 or segment == script_segments[-1]:
                # Extract topic from first segment
                topic = chapter_segments[0]["text"][:50] + "..."

                chapters.append({
                    "number": chapter_num,
                    "title": f"Chapter {chapter_num}: {topic}",
                    "start_time": current_time,
                    "duration": (chapter_words / words_per_minute) * 60
                })

                current_time += (chapter_words / words_per_minute) * 60
                chapter_segments = []
                chapter_words = 0
                chapter_num += 1

        # Generate transcript
        transcript = "\n\n".join([
            f"{seg['speaker']}: {seg['text']}"
            for seg in script_segments
        ])

        return {
            "success": True,
            "metadata": {
                "title": title,
                "description": description,
                "duration_seconds": duration_seconds,
                "duration_formatted": f"{int(duration_seconds // 60)}:{int(duration_seconds % 60):02d}",
                "chapters": chapters,
                "transcript": transcript,
                "hosts": list(set(seg["speaker"] for seg in script_segments))
            }
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "message": f"Error creating podcast metadata: {str(e)}"
        }


def combine_audio_segments(
    tool_context: ToolContext,
    audio_data: bytes
) -> Dict[str, Any]:
    """
    Prepare audio data for storage (no combining needed with text-to-dialogue).

    Args:
        audio_data: Audio bytes from text-to-dialogue API

    Returns:
        Dict containing prepared audio data
    """
    # Text-to-dialogue returns a single audio file, no combining needed
    return {
        "success": True,
        "audio_data": audio_data,
        "message": "Audio ready for storage"
    }


def store_podcast(
    tool_context: ToolContext,
    budget_id: str,
    title: str,
    description: str,
    audio_data: bytes,
    metadata: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Store podcast audio and metadata in Supabase.

    Args:
        budget_id: Associated budget document ID
        title: Podcast title
        description: Episode description
        audio_data: Combined audio file data
        metadata: Podcast metadata (chapters, transcript, etc.)

    Returns:
        Dict containing storage status and podcast URL
    """
    try:
        from tools.budget_tools import get_supabase_client
        import uuid
        from datetime import datetime

        supabase = get_supabase_client()

        # Generate unique filename
        podcast_id = str(uuid.uuid4())
        filename = f"podcasts/{budget_id}/{podcast_id}.mp3"

        # Upload audio to Supabase Storage
        result = supabase.storage.from_("budgets").upload(
            filename,
            audio_data,
            file_options={"content-type": "audio/mpeg"}
        )

        # Get public URL
        audio_url = supabase.storage.from_("budgets").get_public_url(filename)

        # Store podcast metadata in database
        podcast_record = {
            "id": podcast_id,
            "budget_id": budget_id,
            "title": title,
            "description": description,
            "audio_url": audio_url,
            "duration_seconds": metadata.get("duration_seconds"),
            "transcript": metadata.get("transcript"),
            "chapters": metadata.get("chapters"),
            "created_at": datetime.utcnow().isoformat()
        }

        db_result = supabase.table("podcasts").insert(podcast_record).execute()

        return {
            "success": True,
            "podcast_id": podcast_id,
            "audio_url": audio_url,
            "title": title,
            "duration": metadata.get("duration_formatted"),
            "chapters_count": len(metadata.get("chapters", []))
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "message": f"Error storing podcast: {str(e)}"
        }
