#!/usr/bin/env python3
"""
Voice-enabled loan application processing
"""

import streamlit as st
import speech_recognition as sr
import pyttsx3
import json
import re
import threading
import time
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
import logging
import queue
import wave
import pyaudio
import io
import base64

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class VoiceProcessor:
    """Voice processing for loan applications"""
    
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.microphone = None
        self.tts_engine = None
        self.is_listening = False
        self.audio_queue = queue.Queue()
        self.processing_thread = None
        
        # Initialize speech components
        self._initialize_speech_components()
        
        # Voice commands and patterns
        self.voice_commands = {
            'start_application': [
                'start application', 'new application', 'apply for loan', 'loan application'
            ],
            'personal_info': [
                'my name is', 'my age is', 'i am', 'date of birth', 'phone number', 'email'
            ],
            'financial_info': [
                'my income is', 'i earn', 'salary', 'investment', 'savings', 'expenses'
            ],
            'loan_details': [
                'loan amount', 'how much', 'need loan', 'borrow', 'loan for', 'purpose'
            ],
            'submit_application': [
                'submit', 'send application', 'finish', 'done', 'complete'
            ],
            'help': [
                'help', 'what to say', 'instructions', 'how to'
            ],
            'cancel': [
                'cancel', 'stop', 'exit', 'quit'
            ],
            'repeat': [
                'repeat', 'again', 'say again', 'what did you say'
            ]
        }
        
        # Field extraction patterns
        self.field_patterns = {
            'name': [
                r'my name is ([a-zA-Z\s]+)',
                r'i am ([a-zA-Z\s]+)',
                r'call me ([a-zA-Z\s]+)'
            ],
            'age': [
                r'(?:my age|i am|age) (\d+)',
                r'(\d+) years? old'
            ],
            'phone': [
                r'(?:phone|mobile|contact) (\d{10})',
                r'(\d{10})'
            ],
            'email': [
                r'(?:email|mail) ([\w\.-]+@[\w\.-]+\.\w+)'
            ],
            'income': [
                r'(?:income|earn|salary) (?:Rs?|₹|rupees?)?[\s]*([\d,]+\.?\d*)',
                r'(?:monthly|annual) (?:income|salary) (?:Rs?|₹|rupees?)?[\s]*([\d,]+\.?\d*)'
            ],
            'loan_amount': [
                r'(?:loan|borrow|need) (?:Rs?|₹|rupees?)?[\s]*([\d,]+\.?\d*)',
                r'(?:amount|sum) (?:Rs?|₹|rupees?)?[\s]*([\d,]+\.?\d*)'
            ],
            'purpose': [
                r'loan for ([a-zA-Z\s]+)',
                r'purpose is ([a-zA-Z\s]+)',
                r'need loan for ([a-zA-Z\s]+)'
            ],
            'experience': [
                r'(?:experience|work|job) (\d+) years?',
                r'(\d+) years? experience'
            ]
        }
        
        # Application state
        self.application_state = {
            'current_step': 'welcome',
            'collected_data': {},
            'missing_fields': [],
            'confirmation_count': 0
        }
    
    def _initialize_speech_components(self):
        """Initialize speech recognition and synthesis"""
        try:
            # Initialize microphone
            self.microphone = sr.Microphone()
            
            # Initialize TTS engine
            self.tts_engine = pyttsx3.init()
            
            # Configure TTS
            voices = self.tts_engine.getProperty('voices')
            if voices:
                # Try to find a female voice (more professional)
                for voice in voices:
                    if 'female' in voice.name.lower():
                        self.tts_engine.setProperty('voice', voice.id)
                        break
            
            # Set speech rate
            self.tts_engine.setProperty('rate', 150)  # Words per minute
            
            logger.info("Speech components initialized successfully")
            
        except Exception as e:
            logger.error(f"Error initializing speech components: {e}")
            self.tts_engine = None
    
    def speak(self, text: str, wait: bool = True):
        """Convert text to speech"""
        if not self.tts_engine:
            logger.warning("TTS engine not available")
            return
        
        try:
            if wait:
                self.tts_engine.say(text)
                self.tts_engine.runAndWait()
            else:
                # Run in separate thread
                thread = threading.Thread(target=self._speak_worker, args=(text,))
                thread.daemon = True
                thread.start()
                
        except Exception as e:
            logger.error(f"Error in speech synthesis: {e}")
    
    def _speak_worker(self, text: str):
        """Worker function for speech synthesis"""
        try:
            self.tts_engine.say(text)
            self.tts_engine.runAndWait()
        except Exception as e:
            logger.error(f"Error in speech worker: {e}")
    
    def listen_for_speech(self, timeout: int = 5, phrase_time_limit: int = 10) -> Optional[str]:
        """Listen for speech input"""
        if not self.microphone:
            logger.warning("Microphone not available")
            return None
        
        try:
            with self.microphone as source:
                # Adjust for ambient noise
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
                
                logger.info("Listening for speech...")
                audio = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
                
            logger.info("Processing speech...")
            
            # Try to recognize speech using Google Speech Recognition
            try:
                text = self.recognizer.recognize_google(audio)
                logger.info(f"Recognized: {text}")
                return text.lower()
                
            except sr.UnknownValueError:
                logger.warning("Could not understand audio")
                return None
                
            except sr.RequestError as e:
                logger.error(f"Could not request results from speech recognition service: {e}")
                return None
                
        except sr.WaitTimeoutError:
            logger.warning("Listening timeout")
            return None
            
        except Exception as e:
            logger.error(f"Error in speech recognition: {e}")
            return None
    
    def detect_command(self, speech_text: str) -> Optional[str]:
        """Detect voice command from speech"""
        for command, patterns in self.voice_commands.items():
            for pattern in patterns:
                if pattern in speech_text:
                    return command
        
        return None
    
    def extract_entities(self, speech_text: str) -> Dict[str, Any]:
        """Extract entities from speech"""
        entities = {}
        
        for field, patterns in self.field_patterns.items():
            for pattern in patterns:
                try:
                    match = re.search(pattern, speech_text, re.IGNORECASE)
                    if match:
                        value = match.group(1)
                        
                        # Clean up the value
                        if field in ['income', 'loan_amount']:
                            # Remove commas and convert to number
                            value = value.replace(',', '').replace(' ', '')
                            try:
                                value = float(value)
                            except:
                                value = 0
                        
                        entities[field] = value
                        break
                        
                except Exception as e:
                    logger.error(f"Error extracting {field}: {e}")
                    continue
        
        return entities
    
    def process_voice_command(self, command: str, entities: Dict[str, Any]) -> Dict[str, Any]:
        """Process voice command and entities"""
        response = {
            'action': None,
            'message': '',
            'next_step': None,
            'update_state': {}
        }
        
        if command == 'start_application':
            response['action'] = 'start_application'
            response['message'] = "Welcome to the voice loan application! I'll help you apply for a loan using your voice. Let's start with your personal information. What's your full name?"
            response['next_step'] = 'personal_info'
            
        elif command == 'personal_info':
            if 'name' in entities:
                response['action'] = 'update_field'
                response['update_state']['name'] = entities['name']
                response['message'] = f"Thank you {entities['name']}. What's your age?"
                response['next_step'] = 'age'
            else:
                response['message'] = "I didn't catch your name. Could you please tell me your full name?"
                
        elif command == 'age':
            if 'age' in entities:
                response['action'] = 'update_field'
                response['update_state']['age'] = entities['age']
                response['message'] = f"Got it. What's your phone number?"
                response['next_step'] = 'phone'
            else:
                response['message'] = "I didn't catch your age. Could you please tell me your age?"
                
        elif command == 'phone':
            if 'phone' in entities:
                response['action'] = 'update_field'
                response['update_state']['phone'] = entities['phone']
                response['message'] = "Thank you. What's your email address?"
                response['next_step'] = 'email'
            else:
                response['message'] = "I didn't catch your phone number. Could you please tell me your 10-digit phone number?"
                
        elif command == 'email':
            if 'email' in entities:
                response['action'] = 'update_field'
                response['update_state']['email'] = entities['email']
                response['message'] = "Great! Now let's talk about your finances. What's your monthly income?"
                response['next_step'] 'financial_info'
            else:
                response['message'] = "I didn't catch your email. Could you please tell me your email address?"
                
        elif command == 'financial_info':
            if 'income' in entities:
                response['action'] = 'update_field'
                response['update_state']['income'] = entities['income']
                response['message'] = f"Your monthly income is Rs. {entities['income']:,.0f}. What's the loan amount you need?"
                response['next_step'] = 'loan_amount'
            else:
                response['message'] = "I didn't catch your income. Could you please tell me your monthly income?"
                
        elif command == 'loan_amount':
            if 'loan_amount' in entities:
                response['action'] = 'update_field'
                response['update_state']['loan_amount'] = entities['loan_amount']
                response['message'] = f"You need Rs. {entities['loan_amount']:,.0f}. What's the purpose of this loan?"
                response['next_step'] = 'purpose'
            else:
                response['message'] = "I didn't catch the loan amount. Could you please tell me how much you need?"
                
        elif command == 'purpose':
            if 'purpose' in entities:
                response['action'] = 'update_field'
                response['update_state']['purpose'] = entities['purpose']
                response['message'] = f"Got it. Loan for {entities['purpose']}. Let me confirm your application details."
                response['next_step'] = 'confirmation'
            else:
                response['message'] = "I didn't catch the purpose. Could you please tell me what you need the loan for?"
                
        elif command == 'submit_application':
            response['action'] = 'submit_application'
            response['message'] = "Perfect! I'm submitting your application now. Please wait while I process it."
            response['next_step'] = 'processing'
            
        elif command == 'help':
            response['message'] = """I can help you apply for a loan using your voice! Here's what you can say:
            
            - "Start application" to begin
            - "My name is [your name]" for personal info
            - "My income is [amount]" for financial details
            - "I need [amount] loan" for loan amount
            - "Submit" to finish your application
            - "Help" for instructions
            - "Cancel" to stop
            
            Just speak naturally and I'll guide you through the process."""
            
        elif command == 'cancel':
            response['action'] = 'cancel'
            response['message'] = "Application cancelled. You can start again anytime by saying 'start application'."
            response['next_step'] = 'welcome'
            
        elif command == 'repeat':
            response['message'] = "I'll repeat the last instruction. " + self._get_last_instruction()
            
        else:
            # Try to extract entities from general speech
            extracted = self.extract_entities(command)
            if extracted:
                response['action'] = 'extract_entities'
                response['update_state'] = extracted
                response['message'] = f"I understood: {', '.join(extracted.keys())}. Let me continue..."
            else:
                response['message'] = "I didn't understand that. You can say 'help' for instructions."
        
        return response
    
    def _get_last_instruction(self) -> str:
        """Get the last instruction given"""
        step_instructions = {
            'welcome': "Say 'start application' to begin your loan application.",
            'personal_info': "Please tell me your full name.",
            'age': "Please tell me your age.",
            'phone': "Please tell me your 10-digit phone number.",
            'email': "Please tell me your email address.",
            'financial_info': "Please tell me your monthly income.",
            'loan_amount': "Please tell me the loan amount you need.",
            'purpose': "Please tell me the purpose of the loan.",
            'confirmation': "Please say 'submit' to complete your application."
        }
        
        return step_instructions.get(self.application_state['current_step'], "Please say 'help' for instructions.")
    
    def update_application_state(self, update_data: Dict[str, Any]):
        """Update application state"""
        self.application_state['collected_data'].update(update_data)
        
        # Check for missing required fields
        required_fields = ['name', 'age', 'phone', 'email', 'income', 'loan_amount', 'purpose']
        self.application_state['missing_fields'] = [
            field for field in required_fields 
            if field not in self.application_state['collected_data']
        ]
    
    def get_application_summary(self) -> str:
        """Get summary of collected application data"""
        data = self.application_state['collected_data']
        
        summary = f"""Here's your application summary:
        
        Name: {data.get('name', 'Not provided')}
        Age: {data.get('age', 'Not provided')}
        Phone: {data.get('phone', 'Not provided')}
        Email: {data.get('email', 'Not provided')}
        Monthly Income: Rs. {data.get('income', 0):,.0f}
        Loan Amount: Rs. {data.get('loan_amount', 0):,.0f}
        Purpose: {data.get('purpose', 'Not provided')}
        
        Please say 'submit' to complete your application or 'cancel' to start over."""
        
        return summary
    
    def is_application_complete(self) -> bool:
        """Check if application is complete"""
        return len(self.application_state['missing_fields']) == 0
    
    def reset_application(self):
        """Reset application state"""
        self.application_state = {
            'current_step': 'welcome',
            'collected_data': {},
            'missing_fields': [],
            'confirmation_count': 0
        }
    
    def create_voice_ui(self):
        """Create Streamlit UI for voice application"""
        st.header("🎤 Voice Loan Application")
        st.markdown("Apply for a loan using just your voice!")
        
        # Voice status indicator
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if self.is_listening:
                st.error("🔴 Listening...")
            else:
                st.success("🟢 Ready")
        
        with col2:
            current_step = self.application_state['current_step']
            st.info(f"Step: {current_step.replace('_', ' ').title()}")
        
        with col3:
            missing_count = len(self.application_state['missing_fields'])
            st.info(f"Missing: {missing_count} fields")
        
        # Voice control buttons
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("🎤 Start Talking", type="primary", use_container_width=True):
                self.start_voice_session()
        
        with col2:
            if st.button("🔇 Stop Listening", use_container_width=True):
                self.stop_voice_session()
        
        with col3:
            if st.button("🔄 Reset", use_container_width=True):
                self.reset_application()
                st.rerun()
        
        # Application progress
        if self.application_state['collected_data']:
            st.subheader("📋 Application Progress")
            
            # Show collected data
            data = self.application_state['collected_data']
            for field, value in data.items():
                if field == 'income' or field == 'loan_amount':
                    value = f"Rs. {value:,.0f}"
                st.markdown(f"**{field.title()}:** {value}")
            
            # Show missing fields
            if self.application_state['missing_fields']:
                st.warning(f"Still needed: {', '.join(self.application_state['missing_fields'])}")
            
            # Application summary
            if self.is_application_complete():
                st.success("✅ Application Complete!")
                st.markdown(self.get_application_summary())
                
                if st.button("🚀 Submit Application", type="primary", use_container_width=True):
                    self.submit_voice_application()
        
        # Instructions
        with st.expander("📖 Voice Instructions", expanded=True):
            st.markdown("""
            ### How to Use Voice Application:
            
            1. **Click "Start Talking"** to begin
            2. **Speak clearly** into your microphone
            3. **Follow the prompts** given by the voice assistant
            4. **Provide information** for all required fields
            5. **Say "Submit"** when complete
            
            ### Voice Commands:
            - "Start application" - Begin new application
            - "My name is [name]" - Provide your name
            - "My income is [amount]" - Provide monthly income
            - "I need [amount] loan" - Specify loan amount
            - "Submit" - Complete application
            - "Help" - Get instructions
            - "Cancel" - Cancel current application
            
            ### Tips:
            - Speak clearly and at a moderate pace
            - Ensure your microphone is working
            - Complete all required fields
            - Review your application before submitting
            """)
        
        # Audio settings
        with st.expander("⚙️ Audio Settings"):
            st.markdown("**Microphone Test**")
            if st.button("🎤 Test Microphone"):
                self.test_microphone()
    
    def start_voice_session(self):
        """Start voice listening session"""
        if self.is_listening:
            return
        
        self.is_listening = True
        self.processing_thread = threading.Thread(target=self._voice_session_worker)
        self.processing_thread.daemon = True
        self.processing_thread.start()
    
    def stop_voice_session(self):
        """Stop voice listening session"""
        self.is_listening = False
        if self.processing_thread:
            self.processing_thread.join(timeout=1)
    
    def _voice_session_worker(self):
        """Worker for voice session"""
        while self.is_listening:
            try:
                # Listen for speech
                speech_text = self.listen_for_speech(timeout=3, phrase_time_limit=8)
                
                if speech_text:
                    logger.info(f"Voice input: {speech_text}")
                    
                    # Detect command
                    command = self.detect_command(speech_text)
                    
                    # Extract entities
                    entities = self.extract_entities(speech_text)
                    
                    # Process command
                    response = self.process_voice_command(command, entities)
                    
                    # Update state
                    if response.get('update_state'):
                        self.update_application_state(response['update_state'])
                    
                    # Update step
                    if response.get('next_step'):
                        self.application_state['current_step'] = response['next_step']
                    
                    # Speak response
                    if response.get('message'):
                        self.speak(response['message'], wait=False)
                    
                    # Handle actions
                    if response.get('action') == 'submit_application':
                        self.submit_voice_application()
                    elif response.get('action') == 'cancel':
                        self.reset_application()
                    
                    # Update UI
                    st.rerun()
                
                time.sleep(0.1)  # Small delay to prevent CPU overload
                
            except Exception as e:
                logger.error(f"Error in voice session: {e}")
                continue
    
    def test_microphone(self):
        """Test microphone functionality"""
        st.info("Testing microphone... Say something!")
        
        speech_text = self.listen_for_speech(timeout=5, phrase_time_limit=5)
        
        if speech_text:
            st.success(f"✅ Microphone working! I heard: '{speech_text}'")
        else:
            st.error("❌ Microphone not working or no speech detected")
    
    def submit_voice_application(self):
        """Submit voice application"""
        if not self.is_application_complete():
            st.warning("Please complete all required fields first.")
            return
        
        # Create application data
        application_data = self.application_state['collected_data'].copy()
        
        # Add metadata
        application_data.update({
            'application_id': f"VOICE_{int(time.time())}",
            'submission_method': 'voice',
            'submission_timestamp': datetime.now().isoformat(),
            'voice_commands_count': len(self.application_state['collected_data']),
            'application_complete': True
        })
        
        # Simulate processing
        with st.spinner("🤖 Processing voice application..."):
            time.sleep(3)
            
            # Mock decision
            mock_decision = {
                'decision_id': f"DEC_{int(time.time())}",
                'application_id': application_data['application_id'],
                'risk_score': 0.35,
                'risk_level': 'LOW RISK',
                'recommendation': 'APPROVE WITH STANDARD TERMS',
                'processing_time': '2.5 minutes',
                'voice_confidence': 0.92
            }
        
        # Show results
        st.success("🎉 Voice Application Submitted Successfully!")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📋 Application Details")
            for field, value in application_data.items():
                if field not in ['submission_timestamp', 'application_id']:
                    if isinstance(value, (int, float)) and field in ['income', 'loan_amount']:
                        value = f"Rs. {value:,.0f}"
                    st.markdown(f"**{field.title()}:** {value}")
        
        with col2:
            st.subheader("🎯 Decision Result")
            st.markdown(f"**Risk Level:** {mock_decision['risk_level']}")
            st.markdown(f"**Risk Score:** {mock_decision['risk_score']:.2f}")
            st.markdown(f"**Recommendation:** {mock_decision['recommendation']}")
            st.markdown(f"**Processing Time:** {mock_decision['processing_time']}")
            st.markdown(f"**Voice Confidence:** {mock_decision['voice_confidence']:.1%}")
        
        # Speak result
        result_message = f"Congratulations! Your loan application has been approved with {mock_decision['recommendation']}. Your risk level is {mock_decision['risk_level']}."
        self.speak(result_message)
        
        # Reset for new application
        if st.button("🚀 Start New Application", type="primary"):
            self.reset_application()
            st.rerun()

# Initialize voice processor
voice_processor = VoiceProcessor()

def create_voice_application_interface():
    """Create voice application interface"""
    return voice_processor.create_voice_ui()

def start_voice_session():
    """Start voice session"""
    voice_processor.start_voice_session()

def stop_voice_session():
    """Stop voice session"""
    voice_processor.stop_voice_session()
