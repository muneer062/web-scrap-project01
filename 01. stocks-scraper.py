#import necessary libraries
import time
import numpy as np
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains

#  ---  Scraping Yahoo Finance Stock Data  ---  #
driver = webdriver.Chrome()  # Initialize the Chrome WebDriver
driver.maximize_window()  # Open the website

#   ---  Explicit wait   ---*
wait = WebDriverWait(driver, 10)  # Wait for a maximum of 10 seconds for elements to load

# function to check if webpage is fully loaded
def wait_for_page_to_load(driver, wait):  #function to wait for the page to load
	page_title = driver.title     # Get the title of the page
	try:  # Try to wait for the page to load
		wait.until(
			lambda d: d.execute_script("return document.readyState") == "complete"
		)  # Wait until the document is fully loaded
	except:  # If the page does not load within the given time
		print(f"The page \"{page_title}\" did not get fully loaded within the given duration.\n")
	else:  # If the page loads successfully
		print(f"The page \"{page_title}\" is fully loaded.\n")


url = "https://finance.yahoo.com/"  # URL of the page to scrape
driver.get(url)  # Open the URL in the browser
wait_for_page_to_load(driver, wait)  # Wait for the page to load

#-----hover over the 'Markets' tab to reveal the dropdown menu-----#
actions = ActionChains(driver)  # Create an instance of ActionChains

market_menu = wait.until(EC.presence_of_element_located((By.XPATH, '/html[1]/body[1]/div[2]/header[1]/div[1]/div[1]/div[1]/div[4]/div[1]/div[1]/ul[1]/li[3]/a[1]/span[1]')))  # Locate the 'Markets' tab

actions.move_to_element(market_menu).perform()  # Hover over the 'Markets' tab to reveal the dropdown menu

#click on 'trending tickers'
trending_tickers = wait.until(EC.presence_of_element_located((By.XPATH, '/html[1]/body[1]/div[2]/header[1]/div[1]/div[1]/div[1]/div[4]/div[1]/div[1]/ul[1]/li[3]/div[1]/ul[1]/li[4]/a[1]/div[1]')))  # Locate the 'Trending Tickers' tab
trending_tickers.click()  # Click on the 'Trending Tickers' tab
wait_for_page_to_load(driver, wait)  # Wait for the page to load

#click on 'most actives' tab
most_actives = wait.until(EC.element_to_be_clickable((By.XPATH, '/html[1]/body[1]/div[2]/main[1]/section[1]/section[1]/section[1]/section[1]/section[1]/div[1]/nav[1]/ul[1]/li[1]/a[1]/span[1]')))  # Locate the 'Most Actives' tab
most_actives.click()  # Click on the 'Most Actives' tab
wait_for_page_to_load(driver, wait)  # Wait for the page to load

#scrape the stock data
data=[]
while True:
	# scrape
	wait.until(EC.presence_of_element_located((By.TAG_NAME, "table")))  # Wait until the table body is present
	rows = driver.find_elements(By.CSS_SELECTOR, "table tbody tr")  # Locate all rows in the table body
	#print(f"Found {len(rows)} rows in the table.")
	for row in rows:  # Iterate through each row
		values = row.find_elements(By.TAG_NAME, "td")  # Locate all cells in the row
		#texts = [cell.text for cell in values]
		stock={
			"name": values[1].text,
			"symbol": values[0].text,
			"price": values[3].text,
			"change": values[4].text,
			"volume": values[6].text,
			"market_cap": values[8].text,
			"pe_ratio": values[9].text
		}
		data.append(stock)

	# click next button
	try:
		next_button = wait.until(EC.element_to_be_clickable((By.XPATH, "/html[1]/body[1]/div[2]/main[1]/section[1]/section[1]/section[1]/section[1]/section[1]/div[1]/div[3]/div[3]/button[3]/div[1]/*[name()='svg'][1]")))  # Locate the 'Next' button
	except Exception:
		# No more pages or unable to find the next button; exit loop
		print("The \"next\" button is not clickable. We have navigated through all the pages.")
		break
	else:
		next_button.click()  # Click on the 'Next' button
		time.sleep(2)  # Wait for 2 seconds to allow the page to load
		wait_for_page_to_load(driver, wait)
driver.quit()  # Close the browser when done

#    Clean the Data
# Create a DataFrame and strip whitespace from string columns
stocks_df = pd.DataFrame(data).apply(lambda col: col.str.strip() if col.dtype == "object" else col).assign(
		price=lambda df_: pd.to_numeric(df_.price),   # Convert price to numeric 
		change=lambda df_: pd.to_numeric(df_.change.str.replace("+", "")),  # Convert change to numeric after removing '+' sign
		volume=lambda df_: pd.to_numeric(df_.volume.str.replace("M", "")),# Convert volume to numeric after removing 'M' and converting to millions
		market_cap=lambda df_: df_.market_cap.apply(lambda val: float(val.replace("B", "")) if "B" in val else float(val.replace("T", "")) * 1000), # Convert market cap to numeric in billions
		pe_ratio=lambda df_: (        # Convert P/E ratio to numeric, replacing '-' with NaN
			df_               
			.pe_ratio      # Select the 'pe_ratio' column
			.replace("-", np.nan)  # Replace '-' with NaN
			.str.replace(",", "")   # Remove commas
			.pipe(lambda col: pd.to_numeric(col))   # Convert to numeric
		)
	).rename(columns={
		"price": "price_usd",
		"volume": "volume_M",
		"market_cap": "market_cap_B"
	})
stocks_df.to_excel("yahoo-stocks-data.xlsx", index=False)  # Save the DataFrame to an Excel file
print("Data has been successfully scraped and saved to 'yahoo-stocks-data.xlsx'.")