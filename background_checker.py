import pandas as pd
from playwright.sync_api import sync_playwright
import os
import datetime
import re
import time
import random
import winsound  # For audio alarm

# Configuration
CSV_FILE_PATH = r"d:\ai agent code\work automation for vakil\Untitled spreadsheet - Sheet1 (1).csv"
OUTPUT_BASE_DIR = r"d:\ai agent code\work automation for vakil\Bing Search"
KEYWORDS = [
    "Fraud", 
    "Money laundering", 
    "Tax evasion", 
    "Scam", 
    "Criminal activity", 
    "Negative information"
]

def sanitize_filename(name):
    """Sanitizes a string to be safe for filenames."""
    # Remove invalid characters and replace spaces with underscores or keep concise
    name = re.sub(r'[<>:"/\\|?*]', '', name)
    name = name.strip()
    return name

def play_alarm():
    """Plays a sound to alert the user."""
    try:
        # Play a sequence of beeps
        for _ in range(3):
            winsound.Beep(1000, 500) # Frequency 1000Hz, Duration 500ms
            time.sleep(0.1)
    except:
        pass # Ignore if sound fails

def perform_search_and_save(page, query, output_path):
    """Searches Bing and saves the result as PDF."""
    try:
        print(f"    🔍 Searching for: {query}")
        # Navigate to Bing
        # cc=US: Country Code US (Global standard)
        # setlang=en-US: Interface Language English
        try:
             page.goto("https://www.bing.com/?cc=US&setlang=en-US")
        except Exception as nav_err:
             print(f"    ⚠️  Navigation error: {nav_err}. Retrying in 5 seconds...")
             time.sleep(5)
             page.goto("https://www.bing.com/?cc=US&setlang=en-US")

        # Check for CAPTCHA checking - Bing is less aggressive but can still block
        # We look for common block indicators
        if "challenge" in page.url or "search?q=" not in page.url and "bing.com" not in page.url:
            # Simple heuristic
             pass

        # 1. Fill Search Box
        # Bing usually uses name="q" or id="sb_form_q"
        try:
            page.wait_for_selector('[name="q"], #sb_form_q', timeout=10000)
            page.fill('[name="q"], #sb_form_q', query)
        except:
             print("    🛑 Input field not found. You might be blocked.")
             print("    👉 Please solve the CAPTCHA in the browser window.")
             play_alarm()
             print("    ⏳ Waiting for you to solve it...")
             page.wait_for_selector('[name="q"], #sb_form_q', timeout=0)
             page.fill('[name="q"], #sb_form_q', query)

        # 2. Submit Search
        page.keyboard.press("Enter")
        
        # 3. Wait for Results and VALIDATE them
        # We must see #b_results (actual Search Results). 
        # If we see "One last step", "Challenge", or stay on Homepage, we must STOP.
        try:
             # Wait for results
             page.wait_for_selector('#b_results', timeout=8000)
        except:
             # If results didn't appear, check WHY.
             content = page.content()
             
             # CASE A: Blocked / Challenge / One Last Step
             if "One last step" in content or "Please solve the challenge" in content or "challenge" in page.url:
                 print("\n    🛑 'One Last Step' / CAPTCHA Detected!")
                 print("    👉 Please solve the puzzle in the browser.")
                 play_alarm()
                 print("    ⏳ Waiting for you to clear it (checking every 5s)...")
                 
                 # Loop until results appear
                 while True:
                     try:
                         if page.locator('#b_results').count() > 0:
                             print("    ✅ Challenge cleared! Results found.")
                             break
                         time.sleep(5)
                     except:
                         pass
                         
             # CASE B: Still on Homepage (Search failed?)
             elif "search?q=" not in page.url and "bing.com" in page.url:
                  print("    ⚠️  Search didn't submit? Retrying press Enter...")
                  page.keyboard.press("Enter")
                  time.sleep(5)
                  
             # CASE C: Just slow?
             else:
                 pass

        # Check for specific Bing Verification Soft-Block AGAIN (Just in case)
        # "Enhance your search experience with a quick verification"
        content = page.content()
        if "Enhance your search experience with a quick verification" in content:
            print("\n    🛑 Bing Verification/Upsell Prompt Detected!")
            print("    👉 Please click 'Verify' or close the popup in the browser.")
            play_alarm()
            print("    ⏳ Waiting for you to clear it...")
            try:
                page.wait_for_selector('#b_results', timeout=300000) 
            except:
                pass

        # FINAL CHECK: Do we actually have results?
        if page.locator('#b_results').count() == 0:
            print("    ❌ Results NOT found. Skipping PDF save to avoid garbage file.")
            return # Exit function, do not save bad PDF

        # 4. Human-like Delay
        # Increased to 4-8 seconds to reduce Bing Verification prompts
        time.sleep(random.uniform(4, 8))
        
        # 5. Save as PDF with Header/Footer (Date/Time)
        # display_header_footer=True ensures the Date/Time is printed at the top
        page.pdf(
            path=output_path, 
            format="A4",
            print_background=True,
            display_header_footer=True,
            margin={"top": "1cm", "bottom": "1cm", "left": "1cm", "right": "1cm"}
        )
        print(f"    📄 Saved PDF: {os.path.basename(output_path)}")
        
    except Exception as e:
        print(f"    ❌ Error processing query '{query}': {e}")

def main():
    print("\n" + "="*60)
    print("      ROBOT AGENT INITIALIZING... 🤖")
    print("      Version 1.1 (Bing Edition)")
    print("="*60 + "\n")
    
    # 1. Read and Process CSV
    if not os.path.exists(CSV_FILE_PATH):
        print(f"❌ Error: CSV file not found at {CSV_FILE_PATH}")
        print("   👉 Please check the file name.")
        return

    try:
        df = pd.read_csv(CSV_FILE_PATH)
        print(f"📊 Loaded {len(df)} rows from CSV.")
    except PermissionError:
        print("❌ Error: Cannot read the CSV file.")
        print("   👉 Is the file open in Excel? Please CLOSE it and try again.")
        return
    except Exception as e:
        print(f"❌ Error reading CSV: {e}")
        return

    # Forward fill Client and Company names to handle grouped rows
    try:
        df.columns = [c.strip() for c in df.columns]
        if 'Client' in df.columns:
            df['Client'] = df['Client'].ffill()
    except Exception as e:
        print(f"⚠️  Warning processing CSV columns: {e}")
    
    current_date = datetime.datetime.now().strftime("%Y-%m-%d")
    stats_pdfs_created = 0
    stats_errors = 0
    summary_data = [] # List to hold report data
    
    stats_skipped = 0
    
    with sync_playwright() as p:
        # Launch Microsoft Edge
        def launch_browser():
            print("🚀 Launching Microsoft Edge Browser...")
            # STEALTH MODE: Add arguments to hide automation traces
            # This helps allow you to solve CAPTCHAs without errors
            return p.chromium.launch(
                channel="msedge", 
                headless=False,
                args=["--disable-blink-features=AutomationControlled", "--start-maximized"],
                ignore_default_args=["--enable-automation"]
            )

        try:
            browser = launch_browser()
            context = browser.new_context()
            page = context.new_page()
        except Exception as e:
            print(f"❌ Error launching browser: {e}")
            print("   👉 Make sure Microsoft Edge is installed.")
            return
        
        total_rows = len(df)
        print(f"🏁 Starting processing of {total_rows} entries.\n")

        for index, row in df.iterrows():
            # SELF-HEALING: Check if browser is alive
            try:
                if page.is_closed():
                    print("\n    ⚠️  Browser was closed! Relaunching robot...")
                    try:
                        # Try to just open a new page (if browser is active)
                        page = context.new_page()
                    except:
                        # Full restart if browser is dead
                        print("    ♻️  Restarting full browser session...")
                        try:
                            browser = launch_browser()
                            context = browser.new_context()
                            page = context.new_page()
                        except Exception as launch_err:
                            print(f"    ❌ Critical Restart Error: {launch_err}")
                            break # Give up if we can't restart
            except Exception:
                 # Safety net matches above
                 pass

            # Progress Indicator
            progress = f"[{index + 1}/{total_rows}]"
            
            client_name = str(row.get('Client', '')).strip()
            director_name = str(row.get('Director/Shareholder-', '')).strip()
            
            if not director_name or director_name.lower() == 'nan':
                 continue
                 
            print("-" * 50)
            print(f"{progress} Processing: {director_name}")
            print(f"       Client: {client_name}")
            
            company_name = str(row.get('Company/corporate shareholder', '')).strip()
            if company_name.lower() == 'nan':
                company_name = ""

            # Construct Output Directory
            safe_client_name = sanitize_filename(client_name)
            if not safe_client_name:
                safe_client_name = "Unknown_Client"
            
            safe_director_folder = sanitize_filename(director_name)
            if not safe_director_folder:
                 safe_director_folder = "Unknown_Director"
                
            # Structure: Bing Search/{Client}/{Director}/{Date}/
            client_dir = os.path.join(OUTPUT_BASE_DIR, safe_client_name, safe_director_folder, current_date)
            os.makedirs(client_dir, exist_ok=True)
            
            # Perform Searches for each Keyword
            for keyword in KEYWORDS:
                safe_director = sanitize_filename(director_name)
                safe_keyword = sanitize_filename(keyword)
                safe_company = sanitize_filename(company_name)
                
                filename = f"{safe_director}_{safe_keyword}.pdf"
                if safe_company:
                    filename = f"{safe_director}_{safe_company}_{safe_keyword}.pdf"
                
                output_pdf_path = os.path.join(client_dir, filename)
                
                if os.path.exists(output_pdf_path):
                    print(f"    ⏭️  Skipping {filename} (Already exists)")
                    stats_skipped += 1
                    summary_data.append({
                        "Date": current_date,
                        "Client": client_name,
                        "Director": director_name,
                        "Company": company_name,
                        "Keyword": keyword,
                        "Status": "Skipped (Exists)",
                        "PDF File": filename
                    })
                    continue
                
                # Check for "Coffee Break" (Long Pause) to avoid detection
                # Every 50 searches, pause for 30 seconds
                if (stats_pdfs_created + stats_errors + 1) % 50 == 0:
                     print("\n    ☕ Taking a smart coffee break (30s) to avoid robots detection...")
                     time.sleep(30)
                     print("    ▶️  Resuming work...\n")

                # Construct Query
                terms = []
                if director_name:
                    terms.append(director_name)
                if company_name:
                    terms.append(company_name)
                terms.append(keyword)
                
                query = " ".join(terms)
                
                # Retry logic for the specific search action
                # If "page closed" happens during search, the outer loop will catch it next time
                # But we want to retry THIS search immediately if recovered
                try:
                    perform_search_and_save(page, query, output_pdf_path)
                except Exception as inner_e:
                     # Check if it was a closure error
                     if "closed" in str(inner_e).lower() or "target" in str(inner_e).lower():
                         print("    ⚠️  Browser disconnect during search. Will retry next cycle.")
                         # We don't increment stats_errors here because the next loop will "heal" and retry?
                         # Actually, we need to handle the fact that this specific keyword search failed.
                         stats_errors += 1
                         status = "Failed (Browser Closed)"
                     else:
                         stats_errors += 1
                         status = "Failed"


                if os.path.exists(output_pdf_path):
                    stats_pdfs_created += 1
                    status = "Success"
                else:
                    if "status" not in locals(): status = "Failed" # Fallback
                
                # Add to Summary Data
                summary_data.append({
                    "Date": current_date,
                    "Client": client_name,
                    "Director": director_name,
                    "Company": company_name,
                    "Keyword": keyword,
                    "Status": status,
                    "PDF File": filename
                })

        try:
            browser.close()
        except:
            pass
    
    # Generate Summary Report
    if summary_data:
        try:
            print("\n    📝 Generating Summary Report...")
            summary_df = pd.DataFrame(summary_data)
            report_path = os.path.join(OUTPUT_BASE_DIR, f"Summary_Report_{current_date}.xlsx")
            summary_df.to_excel(report_path, index=False)
            print(f"    📊 Report Saved: Summary_Report_{current_date}.xlsx")
        except Exception as e:
            print(f"    ⚠️  Could not save Excel report: {e}")

    print("\n" + "="*60)
    print("      ✅ AUTOMATION COMPLETE")
    print("="*60)
    print(f"      📄 New PDFs Created: {stats_pdfs_created}")
    print(f"      ⏭️  Skipped (Already Done): {stats_skipped}")
    print(f"      📂 Output Folder: {OUTPUT_BASE_DIR}")
    print("="*60 + "\n")
    
    # Happy Completion Sound
    try:
        winsound.Beep(523, 100) # C5
        time.sleep(0.05)
        winsound.Beep(659, 100) # E5
        time.sleep(0.05)
        winsound.Beep(784, 200) # G5
    except:
        pass

    # Automatically open the output folder
    try:
        os.startfile(OUTPUT_BASE_DIR)
        print("🚀 Opened output folder for you.")
    except Exception:
        pass

if __name__ == "__main__":
    main()
