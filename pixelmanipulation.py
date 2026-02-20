import cv2
import numpy as np
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import matplotlib.pyplot as plt
import os

# ==============================
# GLOBAL VARIABLES
# ==============================
original_image_path = None
encrypted_image_path = "encrypted.png"
permutation = None
key_stream = None
image_shape = None


# ==============================
# ENCRYPTION FUNCTION
# ==============================
def encrypt_image():
    global permutation, key_stream, image_shape
    
    if original_image_path is None:
        messagebox.showerror("Error", "Please select an image first.")
        return
    
    try:
        key = int(key_entry.get())
    except:
        messagebox.showerror("Error", "Enter a valid numeric key.")
        return

    img = cv2.imread(original_image_path)
    image_shape = img.shape
    flat_img = img.flatten()

    # Generate permutation
    np.random.seed(key)
    permutation = np.random.permutation(len(flat_img))
    shuffled_img = flat_img[permutation]

    # Generate XOR key stream
    np.random.seed(key)
    key_stream = np.random.randint(0, 256, len(flat_img), dtype=np.uint8)

    # XOR encryption
    encrypted_flat = np.bitwise_xor(shuffled_img, key_stream)
    encrypted_img = encrypted_flat.reshape(image_shape)

    cv2.imwrite(encrypted_image_path, encrypted_img)
    display_image(encrypted_image_path)
    
    messagebox.showinfo("Success", "Image Encrypted Successfully!")


# ==============================
# DECRYPTION FUNCTION
# ==============================
def decrypt_image():
    global permutation, key_stream, image_shape

    if permutation is None:
        messagebox.showerror("Error", "No encrypted image found.")
        return

    encrypted_img = cv2.imread(encrypted_image_path)
    flat_encrypted = encrypted_img.flatten()

    # Reverse XOR
    decrypted_shuffled = np.bitwise_xor(flat_encrypted, key_stream)

    # Reverse permutation
    reverse_perm = np.argsort(permutation)
    original_flat = decrypted_shuffled[reverse_perm]

    original_img = original_flat.reshape(image_shape)

    cv2.imwrite("decrypted.png", original_img)
    display_image("decrypted.png")

    messagebox.showinfo("Success", "Image Decrypted Successfully!")


# ==============================
# SELECT IMAGE
# ==============================
def select_image():
    global original_image_path
    file_path = filedialog.askopenfilename(
        filetypes=[("Image Files", "*.png *.jpg *.jpeg")]
    )
    if file_path:
        original_image_path = file_path
        display_image(original_image_path)


# ==============================
# DISPLAY IMAGE
# ==============================
def display_image(path):
    img = Image.open(path)
    img = img.resize((300, 300))
    img = ImageTk.PhotoImage(img)

    image_label.config(image=img)
    image_label.image = img


# ==============================
# HISTOGRAM ANALYSIS
# ==============================
def show_histogram():
    if not os.path.exists(encrypted_image_path):
        messagebox.showerror("Error", "Encrypt image first.")
        return

    img = cv2.imread(encrypted_image_path, 0)

    plt.hist(img.ravel(), 256, [0, 256])
    plt.title("Encrypted Image Histogram")
    plt.xlabel("Pixel Value")
    plt.ylabel("Frequency")
    plt.show()


# ==============================
# GUI SETUP
# ==============================
root = tk.Tk()
root.title("Image Encryption & Decryption System")
root.geometry("500x600")
root.resizable(False, False)

title_label = tk.Label(root, text="Hybrid Image Encryption System",
                       font=("Arial", 16, "bold"))
title_label.pack(pady=10)

image_label = tk.Label(root)
image_label.pack(pady=10)

select_btn = tk.Button(root, text="Select Image",
                       command=select_image, width=20)
select_btn.pack(pady=5)

key_label = tk.Label(root, text="Enter Secret Key:")
key_label.pack()

key_entry = tk.Entry(root, width=20)
key_entry.pack(pady=5)

encrypt_btn = tk.Button(root, text="Encrypt Image",
                        command=encrypt_image, bg="red",
                        fg="white", width=20)
encrypt_btn.pack(pady=5)

decrypt_btn = tk.Button(root, text="Decrypt Image",
                        command=decrypt_image, bg="green",
                        fg="white", width=20)
decrypt_btn.pack(pady=5)

hist_btn = tk.Button(root, text="Show Histogram",
                     command=show_histogram, width=20)
hist_btn.pack(pady=5)

exit_btn = tk.Button(root, text="Exit",
                     command=root.quit, width=20)
exit_btn.pack(pady=20)

root.mainloop()