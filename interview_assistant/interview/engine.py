# interview_assistant/interview/engine.py
import time
import logging
from dataclasses import dataclass
from enum import Enum, auto
from typing import Optional, Callable, Dict, Any
import threading

from ..config import AUDIO_CONFIG
from ..audio.stt import SpeechToText
from ..audio.tts import TextToSpeech

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class InterviewState(Enum):
    """Possible states of the interview."""
    IDLE = auto()
    ASKING_QUESTION = auto()
    LISTENING = auto()
    PROCESSING = auto()
    FINISHED = auto()

@dataclass
class InterviewMetrics:
    """Track interview metrics."""
    start_time: float = 0.0
    end_time: float = 0.0
    questions_asked: int = 0
    answers_received: int = 0

class InterviewEngine:
    """Manages the interview flow and state."""
    
    def __init__(
        self,
        topic: str = "general",
        thinking_time: int = 10,
        callback: Optional[Callable] = None
    ):
        """Initialize the interview engine."""
        self.topic = topic
        self.thinking_time = thinking_time
        self.callback = callback or (lambda *args, **kwargs: None)
        
        self.state = InterviewState.IDLE
        self.metrics = InterviewMetrics()
        
        # Initialize audio components
        self.stt = SpeechToText(config=AUDIO_CONFIG)
        self.tts = TextToSpeech(cache_dir=AUDIO_CONFIG.get('cache_dir'))
        
        # Thread control
        self._stop_event = threading.Event()
        self._thread = None

    def start_interview(self) -> bool:
        """Start the interview."""
        if self.state != InterviewState.IDLE:
            logger.warning("Interview already in progress")
            return False
            
        self._stop_event.clear()
        self.metrics = InterviewMetrics()
        self.metrics.start_time = time.time()
        
        self._thread = threading.Thread(target=self._run_interview)
        self._thread.daemon = True
        self._thread.start()
        
        return True

    def stop_interview(self):
        """Stop the interview gracefully."""
        self._stop_event.set()
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=2.0)
        self._update_state(InterviewState.FINISHED)
        self.metrics.end_time = time.time()

    def _run_interview(self):
        """Main interview loop."""
        self._update_state(InterviewState.ASKING_QUESTION)
        
        try:
            # Example questions - in a real app, these would come from your knowledge base
            questions = [
                f"Tell me about your experience with {self.topic}.",
                f"What interests you most about {self.topic}?",
                f"How would you approach learning more about {self.topic}?"
            ]
            
            for question in questions:
                if self._stop_event.is_set():
                    break
                
                self._ask_question(question)
                self._countdown_thinking_time()
                self._listen_for_answer()
                self._process_answer()
                self._update_state(InterviewState.ASKING_QUESTION)
        except Exception as e:
            logger.error(f"Error in interview: {e}")
            self._update_state(InterviewState.FINISHED)                