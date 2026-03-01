<h1 align="center">
  <br>
  🚀 Tech Gadgets E-Commerce
  <br>
</h1>

<h4 align="center">A premium, full-stack e-commerce experience crafted with Flask, MongoDB, and Tailwind CSS.</h4>

<p align="center">
  <a href="#key-features">Features</a> •
  <a href="#gallery">Gallery</a> •
  <a href="#tech-stack">Tech Stack</a> •
  <a href="#getting-started">Getting Started</a> •
  <a href="#project-structure">Structure</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8+-blue.svg?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Flask-2.3+-white.svg?style=for-the-badge&logo=flask&logoColor=black" alt="Flask">
  <img src="https://img.shields.io/badge/MongoDB-Atlas-47A248.svg?style=for-the-badge&logo=mongodb&logoColor=white" alt="MongoDB">
  <img src="https://img.shields.io/badge/Supabase-3ECF8E?style=for-the-badge&logo=supabase&logoColor=white" alt="Supabase">
  <img src="https://img.shields.io/badge/Tailwind_CSS-38B2AC.svg?style=for-the-badge&logo=tailwind-css&logoColor=white" alt="Tailwind">
</p>

<hr>

## 📖 Project Overview
"Tech Gadgets" is a comprehensive e-commerce MVP designed to deliver a frictionless online shopping experience. From initial product discovery to cart management and mock checkout, the application seamlessly integrates robust backend architecture with a clean, responsive frontend.

<br/>

## 📸 Gallery
Explore the sleek implementation and responsive design of the platform.

<table align="center" style="width: 100%;">
  <tr>
    <td align="center" style="width: 50%;">
      <img width="100%" src="https://github.com/user-attachments/assets/133e158f-61e3-494d-9453-e233468e04fd" alt="Home & Hero Section" />
      <br><em>Home & Hero Section</em>
    </td>
    <td align="center" style="width: 50%;">
      <img width="100%" src="https://github.com/user-attachments/assets/db47d228-6c57-45b5-91bf-c3af0413b99b" alt="Product Browsing" />
      <br><em>Detailed Product View</em>
    </td>
  </tr>
  <tr>
    <td align="center" style="width: 50%;">
      <img width="100%" src="https://github.com/user-attachments/assets/fd186347-48a1-4d46-86ae-9a703543a511" alt="Detailed Product View" />
      <br><em>Product Browsing</em>
    </td>
    <td align="center" style="width: 50%;">
      <img width="100%" src="https://github.com/user-attachments/assets/5db78795-e051-420b-813b-4d817e9e297e" alt="Interactive Cart & Checkout" />
      <br><em>Admin Dashboard</em>
    </td>
  </tr>
</table>

<br/>

## ✨ Key Features <a name="key-features"></a>

### 👤 Customer Experience
*   **🛍️ Seamless Discovery**: Browse an extensive, categorized catalog of premium tech gadgets.
*   **❤️ Intelligent Wishlist**: Save favorite items across sessions with persistent, database-backed wishlist management.
*   **🛒 Frictionless Checkout**: Fluid cart system moving seamlessly into a simulated checkout flow.
*   **🔒 Secure Authentication**: Robust user registration, login, and session handling utilizing industry-standard password hashing.

### ⚙️ Admin Command Center (`/admin`)
*   **📦 Inventory Control**: Perform complete CRUD operations directly on the product catalog.
*   **🗂️ Category Management**: Dynamically organize and update product categories.
*   **📊 Order Oversight**: Track and oversee user mock orders through a dedicated, protected dashboard.

<br/>

## 🛠️ Tech Stack & Architecture <a name="tech-stack"></a>

| Domain | Technology | Description |
| :--- | :--- | :--- |
| **Frontend** | HTML5, Tailwind CSS, Vanilla JS | Ultra-responsive, CDN-delivered styling with lightweight interactive scripts. |
| **Backend** | Python, Flask | Modular backend routing using Flask Blueprints for strict separation of concerns. |
| **Database** | MongoDB Atlas, `pymongo` | Scalable NoSQL cloud database for products, users, wishlists, and order metadata. |
| **Media** | Supabase Storage | High-performance, secure cloud storage for product images and digital media assets. |
| **Security** | `bcrypt`, `python-dotenv` | Industry-standard password hashing and secure environment variable management. |

### 🔄 System Flow
```text
[ User Browser ] 
       │ 
       ▼ (HTTP Requests)
[ Flask Router (app.py & Blueprints) ] ───▶ [ Jinja2 Templates (HTML/Tailwind) ]
       │                                            │
       ▼ (PyMongo Queries)                          ▼ (Fetch Images)
[ MongoDB Atlas (Cloud Database) ]          [ Supabase Storage ]
```

<br/>

## 🚀 Getting Started <a name="getting-started"></a>

### Prerequisites
* Python 3.8+
* A MongoDB Atlas Account & Cluster
* A Supabase Account (for remote media storage)

### Installation

**1. Clone the repository**
```bash
git clone https://github.com/stebyvarghese1/techgadgets.git
cd techgadgets
```

**2. Initialize Virtual Environment**
```bash
python -m venv .venv
# On Windows:
.venv\Scripts\activate
# On macOS/Linux:
source .venv/bin/activate
```

**3. Install Dependencies**
```bash
pip install -r requirements.txt
```

**4. Configure Environment**
Create a `.env` file in the root directory and populate it with your credentials:
```env
SECRET_KEY=your_highly_secure_secret_key_here
MONGO_URI=mongodb+srv://<username>:<password>@<cluster_name>.mongodb.net/<MONGO_DB>?retryWrites=true&w=majority
MONGO_DB=<db_name>
SUPABASE_URL=
SUPABASE_ANON_KEY=
SUPABASE_SERVICE_ROLE_KEY=
SUPABASE_BUCKET=
FLASK_DEBUG=1
```

**5. Launch the Application**
```bash
python app.py
```
> 🌐 The application will be live at: **`http://127.0.0.1:5000`**

<br/>

## 📂 Project Structure <a name="project-structure"></a>

```text
techgadgets/
├── app.py                 # Core application entrypoint & configuration
├── db.py                  # Database connection utilities
├── requirements.txt       # Python package dependencies
├── .env                   # Environment variables (git-ignored)
├── routes/                # Flask Blueprints (Controllers)
│   ├── public.py          # Public-facing views (Home, Products)
│   ├── auth.py            # Authentication logic
│   ├── admin.py           # Admin dashboard views
│   └── ... 
└── templates/             # Jinja2 HTML Templates
    ├── customer/          # Core shopping experience pages
    ├── admin/             # Admin management pages
    └── components/        # Reusable UI fragments (Navbar, Footer, Cards)
```

<br/>

## 🔌 API Endpoints Matrix

| Feature | Method | Endpoint | Description |
|---|---|---|---|
| **Products** | `GET` | `/api/products` | Retrieve available products |
| **Auth** | `POST` | `/api/auth/login` | Secure user login |
| **Auth** | `POST` | `/api/auth/register` | Register a new user |
| **Wishlist** | `POST` | `/api/wishlist/add` | Append an item to user's wishlist |
| **Admin** | `POST` | `/admin/api/login` | Authenticate into the admin dashboard |

<br/>

## 🤝 Contributing
Contributions, issues, and feature requests are welcome! Feel free to check the [issues page](https://github.com/stebyvarghese1/techgadgets/issues).

<hr>

<div align="center">
  <br>
  <p>Built with ❤️ by <a href="https://github.com/stebyvarghese1">Steby Varghese</a></p>
  <p>
    <a href="https://github.com/stebyvarghese1/techgadgets/stargazers">⭐ Star this repository if you found it useful!</a>
  </p>
</div>
