#!/usr/bin/env python3
"""
Multi-language support for Hindi, Tamil, Bengali, and English
"""

import streamlit as st
from typing import Dict, Any
import json
from googletrans import Translator

class MultiLanguageSupport:
    """Multi-language support system"""
    
    def __init__(self):
        self.translator = Translator()
        self.current_language = 'english'
        
        # Translation dictionary for common terms
        self.translations = {
            'english': {
                'app_title': 'Loan Underwriting Copilot',
                'app_subtitle': 'AI-Powered Risk Assessment & Credit Decision Intelligence',
                'home': 'Home',
                'apply': 'Apply',
                'upload': 'Upload',
                'dashboard': 'Dashboard',
                'loan_application': 'Loan Application',
                'account_number': 'Account Number',
                'total_investment': 'Total Investment',
                'current_balance': 'Current Balance',
                'marital_status': 'Marital Status',
                'gender': 'Gender',
                'installment_size': 'Monthly Installment',
                'due_payment': 'Due Payment',
                'compensation_charged': 'Compensation Charged',
                'client_type': 'Client Type',
                'repayment_mode': 'Repayment Mode',
                'analyze': 'Analyze',
                'reset': 'Reset',
                'risk_assessment': 'Risk Assessment',
                'risk_level': 'Risk Level',
                'recommendation': 'Recommendation',
                'approval_chances': 'Approval Chances',
                'document_upload': 'Document Upload',
                'bank_statement': 'Bank Statement',
                'gst_returns': 'GST Returns',
                'itr_filing': 'ITR Filing',
                'ca_financials': 'CA Financials',
                'processing': 'Processing...',
                'success': 'Success',
                'error': 'Error',
                'warning': 'Warning',
                'info': 'Information',
                'low_risk': 'Low Risk',
                'medium_risk': 'Medium Risk',
                'high_risk': 'High Risk',
                'very_low_risk': 'Very Low Risk',
                'very_high_risk': 'Very High Risk',
                'approve': 'Approve',
                'reject': 'Reject',
                'review': 'Review',
                'approve_standard': 'Approve with Standard Terms',
                'approve_preferential': 'Approve with Preferential Terms',
                'review_additional': 'Review with Additional Documentation',
                'reject_loan': 'Reject Loan',
                'married': 'Married',
                'single': 'Single',
                'divorced': 'Divorced',
                'widowed': 'Widowed',
                'male': 'Male',
                'female': 'Female',
                'other': 'Other',
                'urban': 'Urban',
                'semi_urban': 'Semi-Urban',
                'rural': 'Rural',
                'yes': 'Yes',
                'no': 'No',
                'submit': 'Submit',
                'cancel': 'Cancel',
                'save': 'Save',
                'edit': 'Edit',
                'delete': 'Delete',
                'view': 'View',
                'download': 'Download',
                'upload_file': 'Upload File',
                'choose_file': 'Choose File',
                'drag_drop': 'Drag and drop files here',
                'supported_formats': 'Supported formats: PDF, JPG, PNG',
                'max_file_size': 'Maximum file size: 10MB',
                'processing_time': 'Processing time: 30-60 seconds',
                'quick_assessment': 'Quick Assessment',
                'detailed_analysis': 'Detailed Analysis',
                'credit_memo': 'Credit Memo',
                'real_time_dashboard': 'Real-Time Dashboard',
                'chat_assistant': 'Chat Assistant',
                'voice_input': 'Voice Input',
                'settings': 'Settings',
                'profile': 'Profile',
                'logout': 'Logout',
                'language': 'Language',
                'theme': 'Theme',
                'notifications': 'Notifications',
                'help': 'Help',
                'about': 'About',
                'contact': 'Contact',
                'privacy': 'Privacy',
                'terms': 'Terms',
                'security': 'Security',
                'faq': 'FAQ',
                'support': 'Support',
                'feedback': 'Feedback'
            },
            'hindi': {
                'app_title': 'ऋण अंडरराइटिंग कोपायलट',
                'app_subtitle': 'एआई-संचालित जोखिम मूल्यांकन और क्रेडिट निर्णय बुद्धिमत्ता',
                'home': 'होम',
                'apply': 'आवेदन करें',
                'upload': 'अपलोड करें',
                'dashboard': 'डैशबोर्ड',
                'loan_application': 'ऋण आवेदन',
                'account_number': 'खाता संख्या',
                'total_investment': 'कुल निवेश',
                'current_balance': 'वर्तमान शेष',
                'marital_status': 'वैवाहिक स्थिति',
                'gender': 'लिंग',
                'installment_size': 'मासिक किश्त',
                'due_payment': 'देय भुगतान',
                'compensation_charged': 'मुआवजा लगाया गया',
                'client_type': 'ग्राहक प्रकार',
                'repayment_mode': 'पुनर्भुगतान मोड',
                'analyze': 'विश्लेषण करें',
                'reset': 'रीसेट करें',
                'risk_assessment': 'जोखिम मूल्यांकन',
                'risk_level': 'जोखिम स्तर',
                'recommendation': 'सिफारिश',
                'approval_chances': 'अनुमोदन की संभावना',
                'document_upload': 'दस्तावेज़ अपलोड',
                'bank_statement': 'बैंक स्टेटमेंट',
                'gst_returns': 'जीएसटी रिटर्न',
                'itr_filing': 'आईटीआर फाइलिंग',
                'ca_financials': 'सीए वित्तीय',
                'processing': 'प्रसंस्करण...',
                'success': 'सफलता',
                'error': 'त्रुटि',
                'warning': 'चेतावनी',
                'info': 'जानकारी',
                'low_risk': 'कम जोखिम',
                'medium_risk': 'मध्यम जोखिम',
                'high_risk': 'उच्च जोखिम',
                'very_low_risk': 'बहुत कम जोखिम',
                'very_high_risk': 'बहुत अधिक जोखिम',
                'approve': 'अनुमोदित करें',
                'reject': 'अस्वीकार करें',
                'review': 'समीक्षा करें',
                'approve_standard': 'मानक नियमों के साथ अनुमोदित करें',
                'approve_preferential': 'वरीयता नियमों के साथ अनुमोदित करें',
                'review_additional': 'अतिरिक्त दस्तावेज़ के साथ समीक्षा करें',
                'reject_loan': 'ऋण अस्वीकार करें',
                'married': 'विवाहित',
                'single': 'अविवाहित',
                'divorced': 'तलाकशुदा',
                'widowed': 'विधवा/विधुर',
                'male': 'पुरुष',
                'female': 'महिला',
                'other': 'अन्य',
                'urban': 'शहरी',
                'semi_urban': 'अर्ध-शहरी',
                'rural': 'ग्रामीण',
                'yes': 'हाँ',
                'no': 'नहीं',
                'submit': 'जमा करें',
                'cancel': 'रद्द करें',
                'save': 'सहेजें',
                'edit': 'संपादित करें',
                'delete': 'हटाएं',
                'view': 'देखें',
                'download': 'डाउनलोड करें',
                'upload_file': 'फाइल अपलोड करें',
                'choose_file': 'फाइल चुनें',
                'drag_drop': 'फाइलें यहाँ खींचें और छोड़ें',
                'supported_formats': 'समर्थित प्रारूप: PDF, JPG, PNG',
                'max_file_size': 'अधिकतम फाइल आकार: 10MB',
                'processing_time': 'प्रसंस्करण समय: 30-60 सेकंड',
                'quick_assessment': 'त्वरित मूल्यांकन',
                'detailed_analysis': 'विस्तृत विश्लेषण',
                'credit_memo': 'क्रेडिट मेमो',
                'real_time_dashboard': 'रियल-टाइम डैशबोर्ड',
                'chat_assistant': 'चैट सहायक',
                'voice_input': 'आवाज इनपुट',
                'settings': 'सेटिंग्स',
                'profile': 'प्रोफाइल',
                'logout': 'लॉगआउट',
                'language': 'भाषा',
                'theme': 'थीम',
                'notifications': 'सूचनाएं',
                'help': 'सहायता',
                'about': 'के बारे में',
                'contact': 'संपर्क करें',
                'privacy': 'गोपनीयता',
                'terms': 'नियम और शर्तें',
                'security': 'सुरक्षा',
                'faq': 'अक्सर पूछे जाने वाले प्रश्न',
                'support': 'समर्थन',
                'feedback': 'प्रतिक्रिया'
            },
            'tamil': {
                'app_title': 'கடன் அண்டர்ரைட்டிங் கோபைலட்',
                'app_subtitle': 'AI-இயக்கப்படும் ஆபத்து மதிப்பீடு மற்றும் கடன் முடிவு நுண்ணறிவு',
                'home': 'முகப்பு',
                'apply': 'விண்ணப்பிக்கவும்',
                'upload': 'பதிவேற்றவும்',
                'dashboard': 'டாஷ்போர்டு',
                'loan_application': 'கடன் விண்ணப்பம்',
                'account_number': 'கணக்கு எண்',
                'total_investment': 'மொத்த முதலீடு',
                'current_balance': 'தற்போதைய இருப்பு',
                'marital_status': 'திருமண நிலை',
                'gender': 'பாலினம்',
                'installment_size': 'மாதாந்திர தவணை',
                'due_payment': 'செலுத்த வேண்டிய கட்டணம்',
                'compensation_charged': 'இழப்பீடு வசூலிக்கப்பட்டது',
                'client_type': 'வாடிக்கையாளர் வகை',
                'repayment_mode': 'திருப்பிச் செலுத்தும் முறை',
                'analyze': 'பகுப்பாய்வு செய்யவும்',
                'reset': 'மீட்டமைக்கவும்',
                'risk_assessment': 'ஆபத்து மதிப்பீடு',
                'risk_level': 'ஆபத்து நிலை',
                'recommendation': 'பரிந்துரை',
                'approval_chances': 'அங்கீகார வாய்ப்புகள்',
                'document_upload': 'ஆவணப் பதிவேற்றம்',
                'bank_statement': 'வங்கி கணக்கு விவரம்',
                'gst_returns': 'GST திருப்பிகள்',
                'itr_filing': 'ITR தாக்கல்',
                'ca_financials': 'CA நிதிகள்',
                'processing': 'செயலாக்கம்...',
                'success': 'வெற்றி',
                'error': 'பிழை',
                'warning': 'எச்சரிக்கை',
                'info': 'தகவல்',
                'low_risk': 'குறைந்த ஆபத்து',
                'medium_risk': 'மத்திய ஆபத்து',
                'high_risk': 'அதிக ஆபத்து',
                'very_low_risk': 'மிகக் குறைந்த ஆபத்து',
                'very_high_risk': 'மிக அதிக ஆபத்து',
                'approve': 'அங்கீகரிக்கவும்',
                'reject': 'நிராகரிக்கவும்',
                'review': 'மதிப்பாய்வு செய்யவும்',
                'approve_standard': 'நிலையான விதிமுறைகளுடன் அங்கீகரிக்கவும்',
                'approve_preferential': 'விருப்ப விதிமுறைகளுடன் அங்கீகரிக்கவும்',
                'review_additional': 'கூடுதல் ஆவணங்களுடன் மதிப்பாய்வு செய்யவும்',
                'reject_loan': 'கடனை நிராகரிக்கவும்',
                'married': 'திருமணமானவர்',
                'single': 'திருமணமாகாதவர்',
                'divorced': 'விவாகரத்து பெற்றவர்',
                'widowed': 'விதவை/விதவர்',
                'male': 'ஆண்',
                'female': 'பெண்',
                'other': 'மற்றவை',
                'urban': 'நகர்ப்புறம்',
                'semi_urban': 'அரை-நகர்ப்புறம்',
                'rural': 'கிராமப்புறம்',
                'yes': 'ஆம்',
                'no': 'இல்லை',
                'submit': 'சமர்ப்பிக்கவும்',
                'cancel': 'ரத்து செய்யவும்',
                'save': 'சேமிக்கவும்',
                'edit': 'தொகுக்கவும்',
                'delete': 'நீக்கவும்',
                'view': 'பார்க்கவும்',
                'download': 'பதிவிறக்கவும்',
                'upload_file': 'கோப்பைப் பதிவேற்றவும்',
                'choose_file': 'கோப்பைத் தேர்ந்தெடுக்கவும்',
                'drag_drop': 'கோப்புகளை இங்கே இழுத்து விடவும்',
                'supported_formats': 'ஆதரிக்கப்படும் வடிவமைப்புகள்: PDF, JPG, PNG',
                'max_file_size': 'அதிகபட்ச கோப்பு அளவு: 10MB',
                'processing_time': 'செயலாக்க நேரம்: 30-60 வினாடிகள்',
                'quick_assessment': 'விரைவான மதிப்பீடு',
                'detailed_analysis': 'விரிவான பகுப்பாய்வு',
                'credit_memo': 'கடன் மெமோ',
                'real_time_dashboard': 'ரியல்-டைம் டாஷ்போர்டு',
                'chat_assistant': 'அரட்டை உதவியாளர்',
                'voice_input': 'குரல் உள்ளீடு',
                'settings': 'அமைப்புகள்',
                'profile': 'சுயவிவரம்',
                'logout': 'வெளியேறு',
                'language': 'மொழி',
                'theme': 'தீம்',
                'notifications': 'அறிவிப்புகள்',
                'help': 'உதவி',
                'about': 'பற்றி',
                'contact': 'தொடர்பு கொள்ள',
                'privacy': 'தனியுரிமை',
                'terms': 'விதிமுறைகள்',
                'security': 'பாதுகாப்பு',
                'faq': 'அடிக்கடி கேட்கப்படும் கேள்விகள்',
                'support': 'ஆதரவு',
                'feedback': 'கருத்து'
            },
            'bengali': {
                'app_title': 'ঋণ আন্ডাররাইটিং কোপাইলট',
                'app_subtitle': 'AI-চালিত ঝুঁকি মূল্যায়ন এবং ক্রেডিট সিদ্ধান্ত বুদ্ধিমত্তা',
                'home': 'হোম',
                'apply': 'আবেদন করুন',
                'upload': 'আপলোড করুন',
                'dashboard': 'ড্যাশবোর্ড',
                'loan_application': 'ঋণ আবেদন',
                'account_number': 'অ্যাকাউন্ট নম্বর',
                'total_investment': 'মোট বিনিয়োগ',
                'current_balance': 'বর্তমান ব্যালেন্স',
                'marital_status': 'বৈবাহিক অবস্থা',
                'gender': 'লিঙ্গ',
                'installment_size': 'মাসিক কিস্তি',
                'due_payment': 'দেওয়ার কথিত পেমেন্ট',
                'compensation_charged': 'ক্ষতিপূরণ আরোপিত হয়েছে',
                'client_type': 'ক্লায়েন্ট ধরন',
                'repayment_mode': 'পরিশোধ মোড',
                'analyze': 'বিশ্লেষণ করুন',
                'reset': 'রিসেট করুন',
                'risk_assessment': 'ঝুঁকি মূল্যায়ন',
                'risk_level': 'ঝুঁকি স্তর',
                'recommendation': 'সুপারিশ',
                'approval_chances': 'অনুমোদনের সম্ভাবনা',
                'document_upload': 'ডকুমেন্ট আপলোড',
                'bank_statement': 'ব্যাংক স্টেটমেন্ট',
                'gst_returns': 'GST রিটার্ন',
                'itr_filing': 'ITR ফাইলিং',
                'ca_financials': 'CA আর্থিক',
                'processing': 'প্রক্রিয়াকরণ...',
                'success': 'সাফল্য',
                'error': 'ত্রুটি',
                'warning': 'সতর্কতা',
                'info': 'তথ্য',
                'low_risk': 'কম ঝুঁকি',
                'medium_risk': 'মাঝারি ঝুঁকি',
                'high_risk': 'উচ্চ ঝুঁকি',
                'very_low_risk': 'খুব কম ঝুঁকি',
                'very_high_risk': 'খুব উচ্চ ঝুঁকি',
                'approve': 'অনুমোদন করুন',
                'reject': 'প্রত্যাখ্যান করুন',
                'review': 'পর্যালোচনা করুন',
                'approve_standard': 'মানসম্মত শর্তে অনুমোদন করুন',
                'approve_preferential': 'অগ্রাধিকারমূলক শর্তে অনুমোদন করুন',
                'review_additional': 'অতিরিক্ত ডকুমেন্ট সহ পর্যালোচনা করুন',
                'reject_loan': 'ঋণ প্রত্যাখ্যান করুন',
                'married': 'বিবাহিত',
                'single': 'অবিবাহিত',
                'divorced': 'তালাকপ্রাপ্ত',
                'widowed': 'বিধবা/বিপত্নীক',
                'male': 'পুরুষ',
                'female': 'মহিলা',
                'other': 'অন্যান্য',
                'urban': 'শহুরে',
                'semi_urban': 'আধা-শহুরে',
                'rural': 'গ্রামীণ',
                'yes': 'হ্যাঁ',
                'no': 'না',
                'submit': 'জমা দিন',
                'cancel': 'বাতিল করুন',
                'save': 'সংরক্ষণ করুন',
                'edit': 'সম্পাদনা করুন',
                'delete': 'মুছুন',
                'view': 'দেখুন',
                'download': 'ডাউনলোড করুন',
                'upload_file': 'ফাইল আপলোড করুন',
                'choose_file': 'ফাইল নির্বাচন করুন',
                'drag_drop': 'ফাইল এখানে টেনে আনুন',
                'supported_formats': 'সমর্থিত ফরম্যাট: PDF, JPG, PNG',
                'max_file_size': 'সর্বোচ্চ ফাইল আকার: 10MB',
                'processing_time': 'প্রক্রিয়াকরণ সময়: 30-60 সেকেন্ড',
                'quick_assessment': 'দ্রুত মূল্যায়ন',
                'detailed_analysis': 'বিস্তারিত বিশ্লেষণ',
                'credit_memo': 'ক্রেডিট মেমো',
                'real_time_dashboard': 'রিয়েল-টাইম ড্যাশবোর্ড',
                'chat_assistant': 'চ্যাট সহকারী',
                'voice_input': 'ভয়েস ইনপুট',
                'settings': 'সেটিংস',
                'profile': 'প্রোফাইল',
                'logout': 'লগআউট',
                'language': 'ভাষা',
                'theme': 'থিম',
                'notifications': 'বিজ্ঞপ্তি',
                'help': 'সাহায্য',
                'about': 'সম্পর্কে',
                'contact': 'যোগাযোগ',
                'privacy': 'গোপনীয়তা',
                'terms': 'শর্তাবলী',
                'security': 'নিরাপত্তা',
                'faq': 'প্রায়শই জিজ্ঞাসিত প্রশ্ন',
                'support': 'সহায়তা',
                'feedback': 'প্রতিক্রিয়া'
            }
        }
        
        # RTL language support (for future languages)
        self.rtl_languages = ['arabic', 'urdu', 'hebrew']
        
        # Font configurations for different languages
        self.font_configs = {
            'hindi': {
                'font_family': "'Noto Sans Devanagari', sans-serif",
                'direction': 'ltr'
            },
            'tamil': {
                'font_family': "'Noto Sans Tamil', sans-serif",
                'direction': 'ltr'
            },
            'bengali': {
                'font_family': "'Noto Sans Bengali', sans-serif",
                'direction': 'ltr'
            },
            'english': {
                'font_family': "'Inter', sans-serif",
                'direction': 'ltr'
            }
        }
    
    def get_translation(self, key: str, language: str = None) -> str:
        """Get translation for a key"""
        lang = language or self.current_language
        
        if lang not in self.translations:
            lang = 'english'
        
        return self.translations[lang].get(key, key)
    
    def translate_text(self, text: str, target_language: str) -> str:
        """Translate text using Google Translate API"""
        try:
            if target_language == 'english':
                return text
            
            # Map language names to Google Translate language codes
            lang_codes = {
                'hindi': 'hi',
                'tamil': 'ta',
                'bengali': 'bn',
                'english': 'en'
            }
            
            target_code = lang_codes.get(target_language, 'en')
            
            # Translate the text
            result = self.translator.translate(text, dest=target_code)
            return result.text
            
        except Exception as e:
            # Fallback to dictionary translation
            return self.get_translation(text, target_language)
    
    def get_language_selector(self) -> str:
        """Create language selector UI"""
        languages = {
            'english': '🇬🇧 English',
            'hindi': '🇮🇳 हिन्दी',
            'tamil': '🇮🇳 தமிழ்',
            'bengali': '🇮🇳 বাংলা'
        }
        
        # Create selectbox for language selection
        selected_language = st.selectbox(
            self.get_translation('language'),
            options=list(languages.keys()),
            format_func=lambda x: languages[x],
            key='language_selector'
        )
        
        if selected_language != self.current_language:
            self.current_language = selected_language
            st.rerun()
        
        return selected_language
    
    def get_css_for_language(self, language: str = None) -> str:
        """Get CSS styling for specific language"""
        lang = language or self.current_language
        config = self.font_configs.get(lang, self.font_configs['english'])
        
        css = f"""
        <style>
        body {{
            font-family: {config['font_family']};
            direction: {config['direction']};
        }}
        
        .stTextInput > div > input,
        .stSelectbox > div > div,
        .stNumberInput > div > div,
        .stTextArea > div > textarea {{
            font-family: {config['font_family']} !important;
        }}
        
        .stButton > button {{
            font-family: {config['font_family']} !important;
        }}
        
        .dataframe {{
            font-family: {config['font_family']} !important;
        }}
        
        h1, h2, h3, h4, h5, h6 {{
            font-family: {config['font_family']} !important;
        }}
        
        p, span, div {{
            font-family: {config['font_family']} !important;
        }}
        </style>
        """
        
        return css
    
    def get_localized_form_labels(self) -> Dict[str, str]:
        """Get localized form labels"""
        return {
            'account_number': self.get_translation('account_number'),
            'total_investment': self.get_translation('total_investment'),
            'current_balance': self.get_translation('current_balance'),
            'marital_status': self.get_translation('marital_status'),
            'gender': self.get_translation('gender'),
            'installment_size': self.get_translation('installment_size'),
            'due_payment': self.get_translation('due_payment'),
            'compensation_charged': self.get_translation('compensation_charged'),
            'client_type': self.get_translation('client_type'),
            'repayment_mode': self.get_translation('repayment_mode')
        }
    
    def get_localized_risk_levels(self) -> Dict[str, str]:
        """Get localized risk levels"""
        return {
            'VERY LOW RISK': self.get_translation('very_low_risk'),
            'LOW RISK': self.get_translation('low_risk'),
            'MEDIUM RISK': self.get_translation('medium_risk'),
            'HIGH RISK': self.get_translation('high_risk'),
            'VERY HIGH RISK': self.get_translation('very_high_risk')
        }
    
    def get_localized_recommendations(self) -> Dict[str, str]:
        """Get localized recommendations"""
        return {
            'APPROVE WITH PREFERENTIAL TERMS': self.get_translation('approve_preferential'),
            'APPROVE WITH STANDARD TERMS': self.get_translation('approve_standard'),
            'REVIEW WITH ADDITIONAL DOCUMENTATION': self.get_translation('review_additional'),
            'REJECT LOAN': self.get_translation('reject_loan')
        }
    
    def get_localized_document_types(self) -> Dict[str, str]:
        """Get localized document types"""
        return {
            'Bank Statement': self.get_translation('bank_statement'),
            'GST Returns': self.get_translation('gst_returns'),
            'ITR Filing': self.get_translation('itr_filing'),
            'CA Financials': self.get_translation('ca_financials')
        }
    
    def format_currency(self, amount: float, language: str = None) -> str:
        """Format currency based on language"""
        lang = language or self.current_language
        
        if lang == 'hindi':
            return f"₹{amount:,.2f}"
        elif lang == 'tamil':
            return f"₹{amount:,.2f}"
        elif lang == 'bengali':
            return f"₹{amount:,.2f}"
        else:
            return f"₹{amount:,.2f}"
    
    def format_date(self, date_str: str, language: str = None) -> str:
        """Format date based on language"""
        from datetime import datetime
        
        try:
            date_obj = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
            lang = language or self.current_language
            
            if lang == 'hindi':
                return date_obj.strftime('%d-%m-%Y')
            elif lang == 'tamil':
                return date_obj.strftime('%d-%m-%Y')
            elif lang == 'bengali':
                return date_obj.strftime('%d-%m-%Y')
            else:
                return date_obj.strftime('%d-%m-%Y')
                
        except:
            return date_str
    
    def get_localized_error_messages(self) -> Dict[str, str]:
        """Get localized error messages"""
        return {
            'connection_error': self.get_translation('error') + ': ' + self.translate_text('Connection failed', self.current_language),
            'validation_error': self.get_translation('error') + ': ' + self.translate_text('Please check your input', self.current_language),
            'processing_error': self.get_translation('error') + ': ' + self.translate_text('Processing failed', self.current_language),
            'file_upload_error': self.get_translation('error') + ': ' + self.translate_text('File upload failed', self.current_language),
            'model_error': self.get_translation('error') + ': ' + self.translate_text('Model prediction failed', self.current_language)
        }
    
    def get_localized_success_messages(self) -> Dict[str, str]:
        """Get localized success messages"""
        return {
            'application_submitted': self.get_translation('success') + ': ' + self.translate_text('Application submitted successfully', self.current_language),
            'document_uploaded': self.get_translation('success') + ': ' + self.translate_text('Document uploaded successfully', self.current_language),
            'analysis_completed': self.get_translation('success') + ': ' + self.translate_text('Analysis completed successfully', self.current_language),
            'profile_updated': self.get_translation('success') + ': ' + self.translate_text('Profile updated successfully', self.current_language)
        }
    
    def create_multilingual_navigation(self) -> None:
        """Create multilingual navigation"""
        # Language selector in sidebar
        with st.sidebar:
            st.subheader(self.get_translation('language'))
            self.get_language_selector()
            
            # Apply language-specific CSS
            st.markdown(self.get_css_for_language(), unsafe_allow_html=True)
    
    def get_localized_tabs(self) -> tuple:
        """Get localized tab names"""
        return (
            self.get_translation('home'),
            self.get_translation('apply'),
            self.get_translation('upload'),
            self.get_translation('dashboard'),
            self.get_translation('chat_assistant')
        )

# Initialize multi-language support
ml_support = MultiLanguageSupport()

def get_translation(key: str, language: str = None) -> str:
    """Public function to get translation"""
    return ml_support.get_translation(key, language)

def set_language(language: str) -> None:
    """Set current language"""
    ml_support.current_language = language

def get_current_language() -> str:
    """Get current language"""
    return ml_support.current_language

def create_language_selector() -> str:
    """Create language selector UI"""
    return ml_support.get_language_selector()

def apply_language_styling() -> None:
    """Apply language-specific styling"""
    st.markdown(ml_support.get_css_for_language(), unsafe_allow_html=True)
