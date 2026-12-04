import os
import time

def delete_old_images(folder, days=7):
    """
    Deletes images older than `days` from the specified folder.

    Parameters:
    - folder (str): Path to the folder containing images.
    - days (int): Number of days before an image is considered old and deleted.
    """

    # Get the current time
    current_time = time.time()
    deleted_files = []

    # Iterate through all files in the folder
    for img_name in os.listdir(folder):
        img_path = os.path.join(folder, img_name)

        # Ensure it's an image file
        if img_name.lower().endswith((".jpg", ".jpeg", ".png")):
            file_time = os.path.getmtime(img_path)

            # Check if the file is older than the specified number of days
            if (current_time - file_time) > (days * 86400):  # 86400 seconds in a day
                try:
                    os.remove(img_path)
                    deleted_files.append(img_path)
                    print(f"Deleted: {img_path}")
                except Exception as e:
                    print(f"Error deleting {img_path}: {e}")

    return deleted_files
