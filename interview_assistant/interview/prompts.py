class InterviewPrompts:
    """Contains prompts and templates used during the interview."""
    
    @staticmethod
    def get_welcome_message() -> str:
        """Get the welcome message for the interview."""
        return (
            "Welcome to your AI-powered interview. "
            "I'll ask you questions and listen to your responses. "
            "You'll have time to think after each question. "
            "Let's begin!"
        )
    
    @staticmethod
    def get_question_prompt(topic: str) -> str:
        """Generate a question prompt for the given topic."""
        return f"Ask a relevant interview question about {topic}."
    
    @staticmethod
    def get_follow_up_prompt(previous_answer: str) -> str:
        """Generate a follow-up question based on the previous answer."""
        return (
            f"Based on this answer: \"{previous_answer[:100]}...\", "
            "ask a relevant follow-up question."
        )
    
    @staticmethod
    def get_thinking_time_remaining(seconds: int) -> str:
        """Get a message indicating remaining thinking time."""
        return f"You have {seconds} seconds to think about your answer..."
    
    @staticmethod
    def get_recording_prompt() -> str:
        """Get the message shown when recording the answer."""
        return "Please provide your answer now. I'm listening..."
    
    @staticmethod
    def get_thanks_message() -> str:
        """Get the thank you message at the end of the interview."""
        return "Thank you for participating in this interview. Have a great day!"
    
    @staticmethod
    def get_error_message(error: str) -> str:
        """Get a user-friendly error message."""
        return f"I encountered an error: {error}. Let's continue with the next question."
