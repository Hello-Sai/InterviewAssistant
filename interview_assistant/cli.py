#!/usr/bin/env python3
"""
Command-line interface for the Interview Assistant.
"""
import sys
import time
import argparse
from pathlib import Path
from typing import Optional

# Add the project root to the Python path
sys.path.append(str(Path(__file__).parent.parent))

from interview_assistant.interview.engine import InterviewEngine, InterviewState
from interview_assistant.knowledge.models import KnowledgeBase
from interview_assistant.audio.stt import SpeechToText
from interview_assistant.audio.tts import TextToSpeech

class InterviewCLI:
    """Command-line interface for the Interview Assistant."""
    
    def __init__(self):
        """Initialize the CLI."""
        self.knowledge_base = KnowledgeBase()
        self.engine = InterviewEngine(self.knowledge_base)
        self.setup_callbacks()
        
    def setup_callbacks(self):
        """Set up the callbacks for the interview engine."""
        self.engine.on_state_change = self._on_state_change
        self.engine.on_question = self._on_question
        self.engine.on_thinking = self._on_thinking
        self.engine.on_listening = self._on_listening
        self.engine.on_response = self._on_response
        self.engine.on_error = self._on_error
    
    def run(self, topic: str, thinking_time: int = 10):
        """Run the interview with the given topic and thinking time."""
        self.engine.thinking_time = thinking_time
        print(f"\n=== Starting Interview on: {topic} ===\n")
        print("Press Ctrl+C at any time to end the interview.\n")
        
        try:
            self.engine.start_interview(topic)
            # Wait for the interview to complete or be interrupted
            while self.engine.state != InterviewState.IDLE and \
                  self.engine.state != InterviewState.COMPLETED:
                time.sleep(0.1)
        except KeyboardInterrupt:
            print("\n\nEnding interview...")
            self.engine.stop_interview()
        
        print("\n=== Interview Ended ===\n")
    
    def _on_state_change(self, state: InterviewState):
        """Handle state changes."""
        if state == InterviewState.ASKING_QUESTION:
            print("\n[INTERVIEWER] ", end="", flush=True)
        elif state == InterviewState.THINKING:
            print("\n[THINKING] ", end="", flush=True)
        elif state == InterviewState.LISTENING:
            print("\n[LISTENING] ", end="", flush=True)
        elif state == InterviewState.PROCESSING:
            print("\n[PROCESSING] ", end="", flush=True)
        elif state == InterviewState.COMPLETED:
            print("\n[COMPLETED] Interview finished successfully!")
        elif state == InterviewState.ERROR:
            print("\n[ERROR] An error occurred during the interview.")
    
    def _on_question(self, question: str):
        """Handle a new question."""
        print(f"{question}")
    
    def _on_thinking(self, seconds_left: int):
        """Update the thinking time display."""
        print(f"\r[THINKING] Time remaining: {seconds_left:2d}s ", end="", flush=True)
    
    def _on_listening(self):
        """Indicate that the system is listening."""
        print("\n[LISTENING] Speak now... (press Enter when done)", end="\n> ", flush=True)
    
    def _on_response(self, response: str):
        """Handle the user's response."""
        print(f"\n[YOU] {response}")
    
    def _on_error(self, message: str):
        """Handle errors."""
        print(f"\n[ERROR] {message}")

def parse_arguments():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(description="AI Interview Assistant")
    parser.add_argument(
        "--topic", 
        type=str, 
        default="software development",
        help="Topic for the interview questions"
    )
    parser.add_argument(
        "--thinking-time", 
        type=int, 
        default=10,
        help="Thinking time in seconds (default: 10)"
    )
    return parser.parse_args()

def main():
    """Main entry point for the CLI."""
    args = parse_arguments()
    
    # Create and run the CLI
    cli = InterviewCLI()
    cli.run(topic=args.topic, thinking_time=args.thinking_time)

if __name__ == "__main__":
    main()
