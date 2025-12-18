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
OUTPUT_BASE_DIR = r"d:\ai agent code\work automation for vakil\Google Search"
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
    """Searches Google and saves the result as PDF."""
    try:
        print(f"    🔍 Searching for: {query}")
        # Navigate to Google
        # gl=us: Geolocation US (Global standard)
        # hl=en: Language English
        # pws=0: Disable personalized search (Unbiased)
        try:
             page.goto("https://www.google.com/?gl=us&hl=en&pws=0")
        except Exception as nav_err:
             print(f"    ⚠️  Navigation error: {nav_err}. Retrying in 5 seconds...")
             time.sleep(5)
             page.goto("https://www.google.com/?gl=us&hl=en&pws=0")

        # Check for CAPTCHA
        if "unusual traffic" in page.content() or page.locator('#captcha-form').count() > 0:
            print("\n    🛑 !!! CAPTCHA DETECTED !!!")
            print("    👉 Please solve the CAPTCHA in the browser window manually.")
            print("    🔊 Playing Alarm...")
            play_alarm()
            print("    ⏳ Waiting for you to solve it...")
            # Wait indefinitely for the search input to appear (indicating CAPTCHA is solved)
            page.wait_for_selector('textarea[name="q"], input[name="q"]', timeout=0) 
            print("    ✅ CAPTCHA solved. Resuming...\n")

        # Interact with the search bar
        # Google's search input name is typically "q" or label "Search"
        # Using a broad selector to be safe, or specific name="q"
        try:
            page.wait_for_selector('textarea[name="q"], input[name="q"]', timeout=5000)
            page.fill('textarea[name="q"], input[name="q"]', query)
        except:
             # Double check for captcha if selector failed
             if "unusual traffic" in page.content() or page.locator('#captcha-form').count() > 0:
                print("\n    🛑 !!! CAPTCHA DETECTED !!!")
                print("    👉 Please solve the CAPTCHA in the browser window manually.")
                print("    🔊 Playing Alarm...")
                play_alarm()
                print("    ⏳ Waiting for you to solve it...")
                page.wait_for_selector('textarea[name="q"], input[name="q"]', timeout=0)
                page.fill('textarea[name="q"], input[name="q"]', query)
             else:
                 raise

        
        # Random delay before pressing Enter
        time.sleep(random.uniform(1.0, 3.0))
        
        page.press('textarea[name="q"], input[name="q"]', "Enter")
        
        # Wait for results to load (presence of search results id "search" or specific container)
        # Also check for CAPTCHA again after search
        try:
            page.wait_for_selector("#search", timeout=10000)
        except:
             # Check if it's a captcha again
             if "unusual traffic" in page.content() or page.locator('#captcha-form').count() > 0:
                print("\n    🛑 !!! CAPTCHA DETECTED !!!")
                print("    👉 Please solve the CAPTCHA in the browser window manually.")
                print("    🔊 Playing Alarm...")
                play_alarm()
                print("    ⏳ Waiting for you to solve it...")
                page.wait_for_selector("#search", timeout=0)
             else:
                raise # Re-raise if it's just a timeout not due to CAPTCHA

        # Slight delay to ensure full rendering
        time.sleep(random.uniform(2.0, 5.0)) 
        
        # Save as PDF
        page.pdf(path=output_path, format="A4")
        print(f"    📄 Saved PDF: {os.path.basename(output_path)}")
        
    except Exception as e:
        print(f"    ❌ Error processing query '{query}': {e}")

def main():
    print("\n" + "="*60)
    print("      ROBOT AGENT INITIALIZING... 🤖")
    print("      Version 1.0")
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
        try:
            print("🚀 Launching Microsoft Edge Browser...")
            browser = p.chromium.launch(channel="msedge", headless=False) 
            context = browser.new_context()
            page = context.new_page()
        except Exception as e:
            print(f"❌ Error launching browser: {e}")
            print("   👉 Make sure Microsoft Edge is installed.")
            return
        
        total_rows = len(df)
        print(f"🏁 Starting processing of {total_rows} entries.\n")

        for index, row in df.iterrows():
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
                
            # Structure: Google Search/{Client}/{Director}/{Date}/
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
                    terms.append(f'"{director_name}"')
                if company_name:
                    terms.append(f'"{company_name}"')
                terms.append(keyword)
                
                query = " ".join(terms)
                perform_search_and_save(page, query, output_pdf_path)
                
                if os.path.exists(output_pdf_path):
                    stats_pdfs_created += 1
                    status = "Success"
                else:
                    stats_errors += 1
                    status = "Failed"
                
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

        browser.close()
    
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
