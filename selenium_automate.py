import time
from google import genai
import os
import re
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import sys
import pyperclip
import pyautogui
import random

class HackerRankAutoSolver:
    def __init__(self):
        if sys.platform == "win32":
            os.system("chcp 65001 > nul")  # Set UTF-8 encoding for Windows cmd
            sys.stdout.reconfigure(encoding='utf-8') if hasattr(sys.stdout, 'reconfigure') else None
        
        self.api_keys = [
            "your api key",
            "your api key",  # Your current key
            "your api key"
        ]            
        
        if not self.api_keys:
            raise ValueError("No valid API keys provided")
        
        self.your_email = "your email"
        self.your_pass = "your pass "
        self.current_key_index = 0
        self.driver = webdriver.Chrome()
        self.wait = WebDriverWait(self.driver, 15)
        self.current_page = 1
        self.max_pages = 10
        self.base_url = "https://www.hackerrank.com/contests/competitive-programming-aitr/challenges/filters"
                
    def get_random_client(self):
        """Get a client with random API key - simple version"""
        try:
            # Just pick a random key
            random_key = random.choice(self.api_keys)
            client = genai.Client(api_key=random_key)
            
            # Find which key we're using
            key_index = self.api_keys.index(random_key) + 1
            print(f"🎲 Using random API key {key_index}/{len(self.api_keys)}")
            print("your apikey_value: ",random_key)
            
            return client
            
        except Exception as e:
            print(f"❌ Error with random API key: {e}")
            return None

    def extract_code_from_response(self, ai_response):
        """Extract code from markdown code blocks - improved version"""
        try:
            if "```" not in ai_response:
                return ai_response.strip()

            code_pattern = r'```(?:c\+\+|cpp)?\s*(.*?)\s*```'
            matches = re.findall(code_pattern, ai_response, re.DOTALL)
            
            if matches:
                code = matches[0].strip()
                return code
            
            code = re.sub(r'```[a-zA-Z+]*', '', ai_response)
            code = re.sub(r'```', '', code)
            code = code.strip()
            return code
            
        except Exception as e:
            print(f"Error extracting code: {e}")
            return ai_response
            
    def solve_with_ai(self, problem_text):
        """Use Gemini AI to solve the coding problem"""
        try:
            
            client = self.get_random_client()
            if not client:
                print("❌ No available API keys")
                return None
            
            prompt = f"""
            You are an expert hackerrank competitive programmer. Solve this coding problem and provide ONLY the C++ code solution without any explanation.
            
            Problem:
            {problem_text[:3000]}  # Limit text length to avoid token limits
            
            Requirements:
            1. Provide only the C++ code
            2. No explanations, comments, or markdown
            3. Make sure the code is efficient and correct
            4. Include proper input reading for competitive programming
            5. Use cout for output
            6. Format the code properly
            """
            
            response = client.models.generate_content(
                model="gemini-2.0-flash",
                contents=prompt
            )
            ai_response = response.text.strip()
            print("AI Raw Response:", ai_response)
            
            clean_code = self.extract_code_from_response(ai_response)
            return clean_code

        except Exception as e:
            print("AI Error: ", e)
            return None

    
    def click_on_the_editor(self):
        time.sleep(1)
        pyautogui.click(876, 700)
        print("clicked on expected position of the editor")
   
    def paste_the_code(self):
        time.sleep(0.5)
        pyautogui.hotkey('ctrl', 'a')
        time.sleep(0.5)
        pyautogui.hotkey('ctrl', 'v')
        print("Pasted the code in the editor")

    def submit_solution(self, code):
        """Submit the AI-generated solution to HackerRank using clipboard operations"""
        try:
            print("Attempting to submit solution...")
            
            try:
                pyperclip.copy(code)
                print("Code copied to clipboard")
            except Exception as e:
                print(f"Failed to copy to clipboard: {e}")
                return False
            
            print("🔧 Setting language to C++...")
            try:
                lang_selector = self.wait.until(
                    EC.element_to_be_clickable((By.XPATH, '//*[@id="s2id_select-lang"]/a/div'))
                )
                lang_selector.click()
                time.sleep(2)
                
                lang_input = self.wait.until(
                    EC.element_to_be_clickable((By.XPATH, '//*[@id="select2-drop"]/div/input'))
                )
                lang_input.clear()
                lang_input.send_keys("C++")
                time.sleep(1)
                lang_input.send_keys(Keys.ENTER)
                time.sleep(3)
                print("Language set to C++")
            except Exception as e:
                print(f"Language setting warning: {e}")
            
            print("Preparing editor for clipboard operations...")
            time.sleep(3)
            
            try:
                self.smart_scroll()
                self.click_on_the_editor()
            except Exception as e:
                print("Failed to click Editor")
                print("Error: ", e)
                return False
            
            try:
                self.paste_the_code()
            except Exception as e:
                print("Failed to paste")
                print("Error: ", e)
                return False
            
            print("✅ Paste completed")
            
            # Step 5: Submit the solution with confirmation dialog handling
            print("📤 Looking for submit button...")
            
            # Click the main submit button
            submit_btn = None
            try:
                submit_btn = self.wait.until(
                    EC.element_to_be_clickable((By.XPATH, '//*[@id="codeshell-wrapper"]/div[3]/div[1]/button[2]'))
                )
                
                if submit_btn.is_enabled():
                    self.driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", submit_btn)
                    time.sleep(1)
                    self.driver.execute_script("arguments[0].click();", submit_btn)
                    time.sleep(2)  # Wait for confirmation dialog to appear
                    print("✅ First submit button clicked")
                else:
                    print("❌ First submit button is disabled")
                    return False
            except Exception as e:
                print(f"❌ Failed to click first submit button: {e}")
                return False
            
            # Step 6: Handle the confirmation dialog
            print("📝 Handling confirmation dialog...")
            
            # Wait for confirmation dialog to appear
            time.sleep(3)
            
            # Try multiple selectors for the confirmation "Yes" button
            confirm_selectors = [
                '//*[@id="hr-dialog-4200911040-fbtn-1"]',  # Your specific ID
                "//button[contains(text(), 'Yes, submit')]",
                "//button[contains(text(), 'Submit')]",
                "//button[contains(@class, 'confirm')]",
                "//button[contains(@class, 'btn-primary')]"
            ]
            
            confirmed = False
            for selector in confirm_selectors:
                try:
                    confirm_btn = self.wait.until(
                        EC.element_to_be_clickable((By.XPATH, selector))
                    )
                    
                    if confirm_btn.is_enabled():
                        self.driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", confirm_btn)
                        time.sleep(1)
                        self.driver.execute_script("arguments[0].click();", confirm_btn)
                        print(f"✅ Confirmation submitted using: {selector}")
                        confirmed = True
                        break
                    else:
                        print(f"⚠️ Confirm button found but disabled: {selector}")
                        
                except Exception as e:
                    continue
            
            if not confirmed:
                print("❌ Could not find enabled confirmation button")
                
                # Check if maybe there was no confirmation dialog (sometimes it doesn't appear)
                print("🔍 Checking if submission went through without confirmation...")
                time.sleep(5)
                
                # Look for success indicators
                success_indicators = [
                    "//div[contains(text(), 'Success')]",
                    "//div[contains(text(), 'Accepted')]",
                    "//div[contains(@class, 'success')]",
                    "//div[contains(@class, 'accepted')]"
                ]
                
                for indicator in success_indicators:
                    try:
                        if self.driver.find_element(By.XPATH, indicator):
                            print("✅ Submission successful without confirmation dialog")
                            confirmed = True
                            break
                    except:
                        continue
                
                if not confirmed:
                    return False
            
            # Step 7: Wait for submission results
            print("⏳ Waiting for submission results...")
            time.sleep(15)
            
            return True
            
        except Exception as e:
            print(f"❌ Submission error: {e}")
            return False
    def safe_get_text(self, element):
        """Safely get text from element with Unicode handling"""
        try:
            text = element.text
            # Encode to handle Unicode characters properly
            return text.encode('utf-8', 'ignore').decode('utf-8')
        except Exception as e:
            print(f"Error getting text: {e}")
            return ""
        
        
    def load_credentials(self):
        """Load credentials from environment variables"""
        email = self.your_email
        password = self.your_pass
        
        if not email or not password:
            raise ValueError("Credentials not found in environment variables")
        
        return email, password

    def safe_find_element(self, by, value, timeout=15):
        """Safely find element with timeout"""
        try:
            return WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located((by, value))
            )
        except TimeoutException:
            print(f"Element not found: {value}")
            return None

    def safe_click(self, by, value):
        """Safely click element with retry"""
        try:
            element = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((by, value))
            )
            self.driver.execute_script("arguments[0].click();", element)
            return True
        except Exception as e:
            print(f"Click failed: {e}")
            return False

    def handle_cookies(self):
        """Handle cookie consent if present"""
        try:
            cookie_btn = self.driver.find_element(By.ID, "onetrust-accept-btn-handler")
            cookie_btn.click()
            print("Cookies accepted")
            time.sleep(1)
        except:
            pass  # No cookie banner

    def login(self):
        """Login to HackerRank"""
        print("Logging in...")
        
        try:
            # Navigate to contest page
            self.driver.get(f"{self.base_url}/page:1")
            time.sleep(3)
            
            self.safe_click(By.XPATH,'//*[@id="content"]/div/div[2]/div/a')
            # Handle initial signup buttons
            signup_selectors = [
                "//a[contains(text(), 'Sign up')]",
                "//button[contains(text(), 'Sign up')]",
                "//a[contains(@class, 'signup')]"
            ]
            
            for selector in signup_selectors:
                if self.safe_click(By.XPATH, selector):
                    print("Clicked signup button")
                    time.sleep(2)
                    break
            
            self.handle_cookies()
            
            # Click login button
            login_selectors = [
                '//*[@id="content"]/div/div/div/div[2]/div[2]/div/div[2]/div/div/div[3]/div/a',
                "//button[contains(text(), 'Login')]",
                "//a[contains(@class, 'login')]"
            ]
            
            for selector in login_selectors:
                if self.safe_click(By.XPATH, selector):
                    print("Clicked login button")
                    time.sleep(2)
                    break
            
            # Enter credentials
            email, password = self.load_credentials()
            
            email_field = self.safe_find_element(By.CSS_SELECTOR, "input[name='username']") or\
                         self.safe_find_element(By.CSS_SELECTOR, "input[type='email']") or \
                         self.safe_find_element(By.CSS_SELECTOR, "input[name='email']") 
                         
            
            if email_field:
                email_field.clear()
                email_field.send_keys(email)
                print("Email entered")
            
            password_field = self.safe_find_element(By.CSS_SELECTOR, "input[type='password']")
            if password_field:
                password_field.clear()
                password_field.send_keys(password)
                print("Password entered")
            
            # Submit login
            submit_selectors = [
                "//button[contains(text(), 'Log in')]",
                "button[type='submit']",
                "//button[contains(text(), 'Sign in')]"
            ]
            
            for selector in submit_selectors:
                if self.safe_click(By.CSS_SELECTOR if '[' in selector else By.XPATH, selector):
                    print("Login submitted")
                    break
            
            time.sleep(3)
            return True
            
        except Exception as e:
            print(f"Login failed: {e}")
            return False

    def smart_scroll(self):
        """Scroll page to load all content"""
        print("Scrolling to load content...")
        
        last_height = self.driver.execute_script("return document.body.scrollHeight")
        scroll_attempts = 0
        
        while scroll_attempts < 5:
            # Scroll down
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(1.5)
            
            # Scroll up a bit to trigger lazy loading
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight - 500);")
            time.sleep(1)
            
            new_height = self.driver.execute_script("return document.body.scrollHeight")
            
            if new_height == last_height:
                break
                
            last_height = new_height
            scroll_attempts += 1

    def solve_current_challenge(self):
        """Solve the current challenge using AI"""
        print("Solving challenge with AI...")
        
        try:
            # Wait for problem page to load
            time.sleep(3)
            
            # Get problem content
            problem_element = self.safe_find_element(By.XPATH, '//*[@id="content"]/div/div/section/div/div[2]/div[1]/div/div/div')
            if problem_element:
                problem_text = self.safe_get_text(problem_element)
                print(f"Problem content extracted ({len(problem_text)} characters)")
                
                # Get AI solution
                ai_solution = self.solve_with_ai(problem_text)
                
                if ai_solution:
                    print("AI Solution Generated Successfully!")
                    print("Code Preview:", ai_solution[:200] + "..." if len(ai_solution) > 200 else ai_solution)
                    
                    # Submit the solution
                    if self.submit_solution(ai_solution):
                        print("Solution submitted successfully!")
                    else:
                        print("Failed to submit solution")
                else:
                    print("AI failed to generate solution")
            else:
                print("Could not find problem content")
        
        except Exception as e:
            print(f"Error in solve_current_challenge: {e}")
        
        # Return to challenge list
        print("Returning to challenge list...")
        self.driver.get(f"{self.base_url}/page:{self.current_page}")
        time.sleep(3)
        
        return True

    def process_challenge_cards(self):
        """Process all challenge cards on current page"""
        print("Scanning for challenges...")
        
        # Multiple possible selectors for challenge cards
        card_selectors = [
            "//div[contains(@class, 'challenge-list-item')]",
            "//div[contains(@class, 'challenge-card')]",
            "//div[contains(@class, 'challenge')]//a[contains(@href, '/challenges/')]"
        ]
        
        cards = []
        for selector in card_selectors:
            cards = self.driver.find_elements(By.XPATH, selector)
            if cards:
                print(f"Found {len(cards)} challenges with selector: {selector}")
                break
        
        if not cards:
            print("No challenge cards found")
            return "next"
        
        for i, card in enumerate(cards):
            try:
                # Look for solve button or challenge link
                solve_buttons = [
                    ".//a[contains(text(), 'Solve Challenge')]",
                    ".//a[contains(text(), 'Solve')]",
                    ".//button[contains(text(), 'Solve')]",
                    ".//a[contains(@class, 'solve')]"
                ]
                
                solve_btn = None
                for btn_selector in solve_buttons:
                    try:
                        solve_btn = card.find_element(By.XPATH, btn_selector)
                        break
                    except NoSuchElementException:
                        continue
                
                if solve_btn:
                    challenge_name = card.text.split('\n')[0] if card.text else f"Challenge {i+1}"
                    print(f"Attempting: {challenge_name}")
                    
                    self.driver.execute_script("arguments[0].click();", solve_btn)
                    time.sleep(3)
                    
                    # Solve the challenge
                    if self.solve_current_challenge():
                        return "repeat"  # Re-scan page after solving
                    
            except Exception as e:
                print(f"Error processing card {i+1}: {e}")
                continue
        
        print("No solvable challenges found on this page")
        return "next"

    def navigate_to_page(self, page_number):
        """Navigate to specific page"""
        print(f"Navigating to page {page_number}...")
        self.driver.get(f"{self.base_url}/page:{page_number}")
        time.sleep(3)
        self.current_page = page_number

    def run(self):
        """Main execution loop"""
        try:
            # Login first
            if not self.login():
                print("Cannot continue without login")
                return
            
            print("\n" + "="*50)
            print("STARTING AI CHALLENGE SOLVER")
            print("="*50 + "\n")
            
            while self.current_page <= self.max_pages:
                print(f"\nProcessing page {self.current_page}/{self.max_pages}")
                
                # Ensure we're on the correct page
                if f"page:{self.current_page}" not in self.driver.current_url:
                    self.navigate_to_page(self.current_page)
                
                # Load all content
                self.smart_scroll()
                
                # Process challenges
                action = self.process_challenge_cards()
                
                if action == "repeat":
                    print("Re-scanning current page...")
                    continue
                elif action == "next":
                    self.current_page += 1
                else:
                    break
            
            print(f"\nCompleted scanning {self.max_pages} pages!")
            
        except Exception as e:
            print(f"Critical error: {e}")
        finally:
            print("Closing browser...")
            self.driver.quit()