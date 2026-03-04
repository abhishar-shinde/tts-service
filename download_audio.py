import requests

# The exact signed MP3 URL from your Postman request
url = "https://voice123.com/signed/4I2P97JK/Voice123%20-%20Hindi%20voice%20over%20%20Advertisement%20app%20%20-%20Sahil%20Bhatia.mp3"

# We include the User-Agent and Referer so the website doesn't block us as a bot
headers = {
    "accept": "*/*",
    "accept-language": "en-GB,en-US;q=0.9,en;q=0.8",
    "referer": "https://voice123.com/search?languages=1100&voice_age_genders=1003&additional_services=1001",
    "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36",
    # A simplified version of the cookie just in case the server expects one
    "Cookie": "_gcl_au=1.1.1918030864.1772224168;",
}

print("Initiating download from Voice123...")

try:
    # Send the GET request
    response = requests.get(url, headers=headers, stream=True)

    # Check if the download was successful (HTTP 200 OK)
    if response.status_code == 200:
        with open("hindi_gamer.mp3", "wb") as file:
            # Write the file in chunks just in case it's a large file
            for chunk in response.iter_content(chunk_size=8192):
                file.write(chunk)

        print("✅ Success! 'hindi_gamer.mp3' has been saved to your folder.")
        print(
            "⚠️ ACTION REQUIRED: You MUST convert this to a .wav file before sending it to Qwen!"
        )
    else:
        print(
            f"❌ Failed to download. The server returned Status Code: {response.status_code}"
        )

except Exception as e:
    print(f"❌ An error occurred: {e}")
