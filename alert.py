import os
import smtplib
import time
import datetime
from email.message import EmailMessage
import shutil
import git
from classifier import classify

# Configuration
IMAGE_FOLDER = "UnclassifiedImages"
FLOODED_FOLDER = "FloodedImages"
MODEL_PATH = "CNN_Caret.keras"
GITHUB_REPO_PATH = "INSERT" #Needs to be updated
GITHUB_REMOTE_NAME = "origin"  # Default remote name
GITHUB_COMMIT_MESSAGE = "Updated flooded images"
EMAIL_SENDER = "#######" #Needs to be updated
EMAIL_RECEIVER = "#####" #Needs to be updated
EMAIL_PASSWORD = "#####"  #Needs to be updated


def get_recent_images(folder, days=7):
    """
    Gets images from the last `days` days in the specified folder.
    """
    current_time = time.time()
    recent_images = []

    for img_name in os.listdir(folder):
        img_path = os.path.join(folder, img_name)

        if img_name.lower().endswith((".jpg", ".jpeg", ".png")):
            file_time = os.path.getmtime(img_path)
            if (current_time - file_time) <= (days * 86400):  # 86400 seconds in a day
                recent_images.append(img_path)

    return recent_images


def send_email(flooded_images):
    """
    Sends an email alert with flooded images.
    """
    if not flooded_images:
        return

    msg = EmailMessage()
    msg["Subject"] = "Flood Alert: Flooded Images Detected"
    msg["From"] = EMAIL_SENDER
    msg["To"] = EMAIL_RECEIVER

    msg.set_content(f"The following images have been classified as flooded:\n\n" +
                    "\n".join(flooded_images))

    # Attach images
    for img_path in flooded_images:
        with open(img_path, "rb") as img_file:
            msg.add_attachment(img_file.read(), maintype="image", subtype="jpeg", filename=os.path.basename(img_path))

    # Send email
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(EMAIL_SENDER, EMAIL_PASSWORD)
            server.send_message(msg)
        print("Email sent successfully!")
    except Exception as e:
        print(f"Failed to send email: {e}")


def upload_to_github(flooded_images):
    """
    Uploads flooded images to a GitHub repository.
    """
    if not flooded_images:
        return

    # Ensure flooded images folder exists in the repo
    repo_images_folder = os.path.join(GITHUB_REPO_PATH, "FloodedImages")
    if not os.path.exists(repo_images_folder):
        os.makedirs(repo_images_folder)

    # Move flooded images to the GitHub repository
    for img_path in flooded_images:
        shutil.copy(img_path, repo_images_folder)

    # Commit and push changes to GitHub
    try:
        repo = git.Repo(GITHUB_REPO_PATH)
        repo.git.add(A=True)
        repo.index.commit(GITHUB_COMMIT_MESSAGE)
        repo.git.push(GITHUB_REMOTE_NAME, "main")  # Adjust branch if needed
        print("Flooded images uploaded to GitHub successfully!")
    except Exception as e:
        print(f"Failed to upload to GitHub: {e}")


# Main Execution
recent_images = get_recent_images(IMAGE_FOLDER)
if recent_images:
    classification_results = classify(IMAGE_FOLDER, MODEL_PATH)

    flooded_images = [os.path.join(IMAGE_FOLDER, img) for img in classification_results if classification_results[img]["classification"] == "Flooded"]

    if flooded_images:
        send_email(flooded_images)
        upload_to_github(flooded_images)
    else:
        print("No flooded images detected in the last 7 days.")
else:
    print("No recent images found.")
