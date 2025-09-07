import os
import sys
from selenium import webdriver
from time import sleep
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import Select
from pathlib import Path
import random
import schedule
import re
from twocaptcha import TwoCaptcha
import json
import pyotp


class Preffered:
    def __init__(self):
        self.root = os.path.abspath(os.path.dirname(__file__))
        self.settings = self.read_file('settings')
        self.schedule_time = self.settings[1].strip()
        self.schedule_time_temp = self.schedule_time
        self.login_details = self.read_file('login details')[1:]
        self.api_key = self.read_file('api key')[0]
        #self.setup_captcha()
        if 'no' in self.schedule_time.lower():
            self.schedule_time = None

        else:
            self.schedule_time = int(float(self.schedule_time)*60)
          

    def read_file(self,name,as_file = False, ext = 'txt'):
        try:
            data = []
            filename = str(Path(self.root+f'/{name}.{ext}'))
            if os.path.exists(filename):
                with open(filename, encoding='utf-8') as reader:
                    if as_file:
                        data = reader.read()
                    else:
                        data = reader.read().splitlines()
                
        except Exception as ex:

            print('Read file function: ',ex)
            sys.exit()

        return data

    
    def save_logs(self,text, file_name='logs'):
        try:
           
            file_path = self.root + f'/{file_name}.txt'
            with open(file_path, 'a',encoding='utf-8') as file_object:
                file_object.write(text+'\n')
        except Exception as ex:
            print(ex)
            pass



    def delay(self,s = 0.5,e = 0.7):
        sleep(random.uniform(s,e))   



    def find_elem(self,driver,elem,delay=15):
        try:
            element = WebDriverWait(driver, delay).until(EC.presence_of_all_elements_located((By.XPATH, elem)))
            return element
        except Exception as ex:
            
            if '\n' in (str(ex)):
                pass
            
            elif 'None' not in str(ex):
                print(' :> Find elem',ex)
        
            return False



    def do_click(self,driver,elem,js=False,scroll=False,d=0.2):
        try:
            status = False
            if scroll:
                try:
                    driver.execute_script("arguments[0].scrollIntoView()",elem)
                    sleep(1)
                except:
                    pass

            if js:
                ActionChains(driver).move_to_element(elem).pause(d).perform()
                driver.execute_script('arguments[0].click()',elem)
                self.delay()

            else:
                ActionChains(driver).move_to_element(elem).pause(d).click().perform()
                self.delay()
                
            status = True
        except:
            pass


        return status


    def type_text(self,driver,xp,text,js=False,clear = False,enter=False,d = 15):
        try:
            status = False
            elem = self.find_elem(driver,xp,d)
            if elem:
                #self.delay(0.4,0.5)
                elem[0].clear()

                if enter:
                    #elem[0].send_keys(text)
                    ActionChains(driver).move_to_element(elem[0]).click().pause(0.5).send_keys(text).pause(2).send_keys(Keys.RETURN).perform()
                else:
                    #ActionChains(driver).move_to_element(elem[0]).click().pause(0.5).send_keys(text).perform()
                    if js:
                        driver.execute_script('arguments[0].value=arguments[1]',elem[0],text)
                    else:
                        elem[0].send_keys(text)
                        #ActionChains(driver).move_to_element(elem[0]).click().pause(0.5).send_keys(text).perform()
                    self.delay(0.1,0.2)
                
                status = True
                
        except Exception as ex:
            pass

        return status



    def get_callback_object(self,driver):
        try:
            callback = site_key = False
            find_callback = """
                            function findRecaptchaClients() {
                            // eslint-disable-next-line camelcase
                            if (typeof (___grecaptcha_cfg) !== 'undefined') {
                                // eslint-disable-next-line camelcase, no-undef
                                return Object.entries(___grecaptcha_cfg.clients).map(([cid, client]) => {
                                const data = { id: cid, version: cid >= 10000 ? 'V3' : 'V2' };
                                const objects = Object.entries(client).filter(([_, value]) => value && typeof value === 'object');

                                objects.forEach(([toplevelKey, toplevel]) => {
                                    const found = Object.entries(toplevel).find(([_, value]) => (
                                    value && typeof value === 'object' && 'sitekey' in value && 'size' in value
                                    ));
                                    if (found) {
                                    const [sublevelKey, sublevel] = found;

                                    data.sitekey = sublevel.sitekey;
                                    const callbackKey = data.version === 'V2' ? 'callback' : 'promise-callback';
                                    const callback = sublevel[callbackKey];
                                    if (!callback) {
                                        data.callback = null;
                                        data.function = null;
                                    } else {
                                        data.function = callback;
                                        const keys = [cid, toplevelKey, sublevelKey, callbackKey].map((key) => `['${key}']`).join('');
                                        data.callback = `___grecaptcha_cfg.clients${keys}`;
                                    }
                                    }
                                });
                                return data;
                                });
                            }
                            return [];
                            }    
            
            
            """

            temp_callback = driver.execute_script(f'{find_callback}; return findRecaptchaClients(); ')
            callback = json.loads(json.dumps(temp_callback[0]))['callback']
            site_key = json.loads(json.dumps(temp_callback[0]))['sitekey']
        except:pass
        return callback,site_key


    def solve_captcha(self,driver):
        print(' :> Solving captcha')
        for i in range(3):
            try:
                callback,site_key = self.get_callback_object(driver)
                if not callback:
                    continue
                #print(callback,site_key)
                solver = TwoCaptcha(self.api_key, recaptchaTimeout=120)
                
                # Get CAPTCHA token
                result = solver.recaptcha(
                    sitekey=site_key,
                    url="https://preferred411.com/"
                )

                #print(result)
                token = result['code']
                print(token)

                # Trigger the callback with the token safely
                driver.execute_script(f'{callback}("{token}")')
                return True
            except Exception as ex:
                print(' :> Solve captcha:',ex)


        return False


    def get_driver(self,profile_path):
        captcha_ext_path = str(Path(self.root+'/2cap.zip'))
        options = webdriver.ChromeOptions()
        options.add_argument("disable-infobars")
        options.add_argument("start-maximized")   
        options.add_argument("test-type")
        options.add_argument('log-level=3')
        #options.add_argument('user-data-dir=%s' % profile_path)
        options.add_experimental_option("useAutomationExtension", False)
        options.add_experimental_option("excludeSwitches", ['enable-automation','enable-logging'])
        options.add_argument("disable-blink-features")
        options.add_argument('disable-blink-features=AutomationControlled')  
        options.add_experimental_option("detach", True)
        prefs = {"homepage": "about:blank","credentials_enable_service": False,"profile.password_manager_enabled": False,"profile.default_content_setting_values.notifications": 2}
        options.add_experimental_option("prefs", prefs)
        #options.add_argument(f'load-extension={captcha_ext_path}')
        #options.add_extension(captcha_ext_path)
        #options.add_argument(f'proxy-server={proxy}') 


        driver = webdriver.Chrome(options=options)
        driver.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {
            "source":
                "const newProto = navigator.__proto__;"
                "delete newProto.webdriver;"
                "navigator.__proto__ = newProto;"
                """Object.defineProperty(navigator, 'maxTouchPoints', {
        get: () => 1
        })"""
            })
        
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        sleep(1)
        #driver.switch_to.window(driver.window_handles[0])
      
        
        return driver


    def setup_captcha(self):
        try:
    
            file = Path(self.root + '/2cap/common/config.js')
            # Read the original text
            text = file.read_text()
      

            # Use re.sub to replace the API key
            new_text = re.sub(r'apiKey: "(.*?)"', f'apiKey: "{self.api_key}"', text)
            
            # Write the modified text back to the file
            file.write_text(new_text)
        except Exception as ex:
            print(' :> Setup captcha',ex)


    # def solve_captcha(self,driver):
    #     status = False
    #     print(' :> Solving captcha')
    #     for i in range(160):
    #         try:
    #             xp = '//*[text()="Captcha solved!"]'
    #             elem = self.find_elem(driver,xp,3)
    #             if elem:
    #                 print(' :> Captcha solved')
    #                 status = True
    #                 break
                
    #             else:
    #                 sleep(1)
    #         except Exception as ex:
    #             print(' :> Solve captcha',ex)

    #     return status




    def get_totp_code(self,secret_key):
        try:
            code = None

            # Replace this with the secret key you got from the website

            # Create a TOTP object
            totp = pyotp.TOTP(secret_key)

            # Generate a TOTP code
            code = totp.now()
        except Exception as ex:
            print(' :> Get otp:',ex)

        return code
    

    def login(self,driver,email,password,secret_key):
        try:

            status = False
            driver.get('https://preferred411.com/companion/sign-in')
            sleep(3)


            #Check if alreayd logged in
            if 'sign-in' not in driver.current_url:

                return True

            #If cookies accpet
            xp = '//*[text()="Accept"]'
            elem = self.find_elem(driver,xp)
            if elem:
                self.do_click(driver,elem[0])

            #Enter email
            xp = '//*[@name="companion_id"]'
            if not self.type_text(driver,xp,email,d = 7):
                if 'sign-in' not in driver.current_url:
                    return True
                
                print(' :> Email field not found, please check source code')
                
                os._exit(0)

            #Enter password
            xp = '//*[@name="password"]'
            if not self.type_text(driver,xp,password):
                print(' :> Password field not found, please check source code')
                os._exit(0)


            #Remember me
            xp = '//*[@type="checkbox"]'
            elem = self.find_elem(driver,xp)
            if elem:
                self.do_click(driver,elem[0],True)

            
            #CLick login
            xp = '//*[text()="Sign In"]'
            elem = self.find_elem(driver,xp)
            if not elem:
                print(' :> Log into account button not found, please check source code')
                os._exit(0)

            self.do_click(driver,elem[0])



            #Get code
            xp = '//*[@name="code"]'
            elem = self.find_elem(driver,xp)
            if elem:
                code = self.get_totp_code(secret_key)
                if not code:
                    print(' :> Failed to get code, please check if secret key is correct')
                    return status
                    #os._exit(0)
                    
                if not self.type_text(driver,xp,code,enter = True):
                    #print(' :> Failed to type code, please check')
                    pass
                    #os._exit(0)  
            #Wait untill logged in
            xp = '//*[text()="Logout"]'
            elem = self.find_elem(driver,xp,100)
            if elem:
                status = True


        except Exception as ex:
            print(' :> Login:',ex)
        
        return status

    def logout(self,driver):
        try:
            xp = '//button[text()="Logout"]'
            elem = self.find_elem(driver,xp)
            if elem:
                self.do_click(driver,elem[0])
                sleep(7)

        except Exception as ex:
            print(' :> ',ex)


    def fill_form(self,driver):
        try:

            status = False
            #Click available now
            xp = '//button[text()="Available Nows"]'
            elem = self.find_elem(driver,xp)
            if not elem:
                driver.get('https://preferred411.com/companion/ads')
                sleep(4)
                #print(' :> Available now button not found')
                #return False
                #os._exit(0)
            
            else:
                sleep(2)
                self.do_click(driver,elem[0])
            
            #Click re-post available now ad
            #text()="Re-Post Available Now Ad" or 
            #xp = '//button[text()="Post Available Now Ad"]'
            xp = '//button[text()="Post Available Now Ad" or text()="Re-Post Available Now Ad"]'
            elem = self.find_elem(driver,xp)
            if not elem:
                print(' :> Repost button not found')
                return False
                #os._exit(0)
            
            sleep(2)
            self.do_click(driver,elem[0])




            #Select i do incalls
            xp = '//*[@name="in_calls"]'
            elem = self.find_elem(driver,xp,60)
            if not elem:
                print(' :> In-calls field not found, please check source code')
                return False
                #os._exit(0)
            
            sleep(2)
            if not elem[0].is_selected():
                self.do_click(driver,elem[0])
    

            #Select i do out calls
            xp = '//*[@name="out_calls"]'
            elem = self.find_elem(driver,xp,2)
            if not elem:
                print(' :> Out-calls field not found, please check source code')
                return False
                os._exit(0) 
                    
            if not elem[0].is_selected():
                self.do_click(driver,elem[0],True)


            #Select show my review
            xp = '//*[@name="show_review" or @name="show_reviews"]'
            elem = self.find_elem(driver,xp,0.1)
            if elem:
                if not elem[0].is_selected():
                    self.do_click(driver,elem[0],True)


            #Select show my website
            xp = '//*[@name="show_website"]'
            elem = self.find_elem(driver,xp,0.1)
            if elem:
                if not elem[0].is_selected():
                    self.do_click(driver,elem[0],True)


            #Select show my photos
            xp = '//*[@name="show_photos"]'
            elem = self.find_elem(driver,xp,2)
            if not elem:
                print(' :> Show photos field not found, please check source code')
                return False
                #os._exit(0) 
                    
            if not elem[0].is_selected():
                self.do_click(driver,elem[0],True)

            #If failed to solve captcha, check source code

            # if not self.solve_captcha(driver):
            #     print(' :> Failed to solve captcha, trying again')
            #     return status

                #os._exit(0)
           
            #Click on post available ad now
            #xp = '//button[text()="Post Available Now Ad"]'
            is_solved = False
            for i in range(3):
                if not self.solve_captcha(driver):
                    continue
               
                xp = '//button[text()="Post Available Now Ad" or text()="Update Available Now Ad"]'
                elem = self.find_elem(driver,xp,8)
                if not elem:
                    print(' :> Post ad button not found, please check source code')
                    #return False
                    os._exit(0) 
                        
                else:
                    self.do_click(driver,elem[0],True)
                    sleep(5)

                    # xp = '//*[text()="The captcha field is required."]'
                    # elem = self.find_elem(driver,xp,4)
                    # if elem:
                    #     self.solve_captcha(driver)
                

                #Wait until posted
                for i in range(10):
                    if 'create' not in driver.current_url:
                        status = True
                        print(' :> Successfully posted')
                        is_solved = True
                        break

                    else:
                        sleep(5)

                

                if is_solved:
                    break
        except Exception as ex:
            print(' :> Fill form:',ex)

   
        return status


    def create_ad(self):
        print(' :> Process started')
        for i in range(len(self.login_details)):
            try:
                email, password, secret_key = self.login_details[i].split(',')

                print(' :> Account:',email)
                #Driver
                profile_path = str(Path(self.root + f'/Profile/{email}'))
     
                driver = self.get_driver(profile_path)
              
                #Login
                if not self.login(driver,email,password,secret_key):
                    print(' :> Failed to login')
                    driver.quit()
                    continue
             
                
                #Fill form
                # #If failed to create ad then try again
                for i in range(2):
                    if self.fill_form(driver):
                        break

                    else:
                        driver.get('https://preferred411.com/companion')
                        sleep(4)


            except Exception as ex:
                print(' :> Turn on:',ex)

            self.logout(driver)

            #Close browser
            try:
                driver.quit()
            except:
                pass



    def start(self):
        try:
            self.create_ad()
            print(f' :> Going to schedule task to run after every {self.schedule_time_temp} hour')
            if self.schedule_time:
                schedule.every(self.schedule_time).minutes.do(self.create_ad)
                print(f' :> Successfully scheduled..')
                while True:
                    schedule.run_pending()
                    sleep(1)  # Avoids high CPU usage 

            # else:
            #     self.create_ad()           

        except Exception as ex:
            print(' :> Start',ex)
