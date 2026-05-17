// ===============================
// Village Workforce Connect
// Frontend Authentication Script
// Compatible with your Flask backend
// ===============================

// Backend API URL
const API_BASE_URL = "http://127.0.0.1:5000";

// Current mode: "login" or "register"
let currentMode = "login";

// Wait until DOM is fully loaded
document.addEventListener("DOMContentLoaded", () => {
  // DOM Elements
  const formTitle = document.getElementById("formTitle");
  const registerFields = document.getElementById("registerFields");
  const authForm = document.getElementById("authForm");

  // ===============================
  // Show Login Form
  // ===============================
  window.showLogin = function () {
    currentMode = "login";
    formTitle.textContent = "Login";
    registerFields.style.display = "none";
    authForm.reset();
  };

  // ===============================
  // Show Register Form
  // ===============================
  window.showRegister = function () {
    currentMode = "register";
    formTitle.textContent = "Register";
    registerFields.style.display = "block";
    authForm.reset();
  };

  // ===============================
  // Handle Form Submission
  // ===============================
  authForm.addEventListener("submit", async (e) => {
    e.preventDefault();

    if (currentMode === "register") {
      await handleRegister();
    } else {
      await handleLogin();
    }
  });

  // ===============================
  // Register Function
  // ===============================
  async function handleRegister() {
    const userData = {
      name: document.getElementById("name").value.trim(),
      phone: document.getElementById("phone").value.trim(),
      village: document.getElementById("village").value.trim(),
      role: document.getElementById("role").value,
      password: document.getElementById("password").value.trim(),
    };

    // Validation
    if (
      !userData.name ||
      !userData.phone ||
      !userData.village ||
      !userData.password
    ) {
      alert("Please fill in all registration fields.");
      return;
    }

    try {
      const response = await fetch(`${API_BASE_URL}/register`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(userData),
      });

      const result = await response.json();

      if (result.success) {
        alert(
          `${result.message}\n\nYour User ID is: ${result.user_id}\nPlease save this User ID for login.`,
        );

        // Automatically switch to login form
        showLogin();

        // Pre-fill generated User ID
        document.getElementById("user_id").value = result.user_id;
      } else {
        alert(result.message);
      }
    } catch (error) {
      console.error("Registration Error:", error);
      alert("Unable to connect to the backend server.");
    }
  }

  // ===============================
  // Login Function
  // ===============================
  async function handleLogin() {
    const loginData = {
      user_id: document.getElementById("user_id").value.trim(),
      password: document.getElementById("password").value.trim(),
    };

    // Validation
    if (!loginData.user_id || !loginData.password) {
      alert("Please enter User ID and Password.");
      return;
    }

    try {
      const response = await fetch(`${API_BASE_URL}/login`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(loginData),
      });

      const result = await response.json();

      if (result.success) {
        alert(`Welcome, ${result.user.name}!`);

        // Save logged-in user data in browser storage
        localStorage.setItem("loggedInUser", JSON.stringify(result.user));

        // Redirect to dashboard (create dashboard.html later)
        window.location.href = "dashboard.html";
      } else {
        alert(result.message);
      }
    } catch (error) {
      console.error("Login Error:", error);
      alert("Unable to connect to the backend server.");
    }
  }

  // Initialize with Login form
  showLogin();
});

// Functionality

