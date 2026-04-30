-- ============================================================
-- Student Portfolio Generator — Database Schema
-- Portfolio-focused (NOT resume-focused)
-- MySQL 8.0+
-- ============================================================

CREATE DATABASE IF NOT EXISTS student_portfolio_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE student_portfolio_db;

-- ============================================================
-- USERS TABLE
-- ============================================================
CREATE TABLE IF NOT EXISTS users (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    full_name       VARCHAR(150) NOT NULL,
    username        VARCHAR(80)  NOT NULL UNIQUE,
    email           VARCHAR(150) NOT NULL UNIQUE,
    password_hash   VARCHAR(256) NOT NULL,
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================
-- TEMPLATES TABLE
-- ============================================================
CREATE TABLE IF NOT EXISTS templates (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    template_name   VARCHAR(100) NOT NULL,
    template_file   VARCHAR(100) NOT NULL,
    preview_image   VARCHAR(200),
    category        ENUM('minimal','bento-dark','bento-sage') NOT NULL DEFAULT 'minimal',
    is_active       TINYINT(1) DEFAULT 1
);

-- ============================================================
-- PORTFOLIOS TABLE
-- Core portfolio branding data
-- ============================================================
CREATE TABLE IF NOT EXISTS portfolios (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    user_id         INT NOT NULL,
    title           VARCHAR(200) NOT NULL,          -- internal label
    template_id     INT DEFAULT 1,

    -- Personal branding
    display_name    VARCHAR(150),                   -- shown on portfolio (can differ from username)
    tagline         VARCHAR(200),                   -- e.g. "Frontend Developer & UI Designer"
    bio             TEXT,                           -- 2–3 line short bio
    location        VARCHAR(100),
    availability    ENUM('available','busy','not_available') DEFAULT 'available',
    profile_photo   VARCHAR(300),                   -- path to uploaded photo

    -- Contact & socials
    contact_email   VARCHAR(150),
    github_url      VARCHAR(300),
    linkedin_url    VARCHAR(300),
    twitter_url     VARCHAR(300),
    website_url     VARCHAR(300),

    -- Tech stack (comma-separated tags)
    tech_stack      TEXT,

    -- Stats (optional, for design3)
    years_exp       VARCHAR(10),                    -- e.g. "05+"
    projects_count  VARCHAR(10),                    -- e.g. "20+"

    -- Quote (optional, for design3)
    quote           TEXT,

    -- Status
    is_finalized    TINYINT(1) DEFAULT 0,
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id)     REFERENCES users(id)     ON DELETE CASCADE,
    FOREIGN KEY (template_id) REFERENCES templates(id) ON DELETE SET NULL
);

-- ============================================================
-- PROJECTS TABLE
-- Most important: each portfolio can have many projects
-- ============================================================
CREATE TABLE IF NOT EXISTS projects (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    portfolio_id    INT NOT NULL,
    title           VARCHAR(200) NOT NULL,
    description     TEXT,
    tech_tags       TEXT,                           -- comma-separated: "React,Node.js,MongoDB"
    live_url        VARCHAR(300),
    github_url      VARCHAR(300),
    year            VARCHAR(10),
    is_featured     TINYINT(1) DEFAULT 0,
    sort_order      INT DEFAULT 0,
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (portfolio_id) REFERENCES portfolios(id) ON DELETE CASCADE
);

-- ============================================================
-- PROJECT IMAGES TABLE
-- Multiple images per project
-- ============================================================
CREATE TABLE IF NOT EXISTS project_images (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    project_id      INT NOT NULL,
    image_path      VARCHAR(300) NOT NULL,
    is_primary      TINYINT(1) DEFAULT 0,
    sort_order      INT DEFAULT 0,

    FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE
);

-- ============================================================
-- SEED TEMPLATES
-- ============================================================
INSERT INTO templates (template_name, template_file, preview_image, category, is_active) VALUES
('Minimal Elegant',  'template1.html', 'preview1.png', 'minimal',     1),
('Bento Dark',       'template2.html', 'preview2.png', 'bento-dark',  1),
('Bento Sage Green', 'template3.html', 'preview3.png', 'bento-sage',  1);

-- ============================================================
-- ADMINS TABLE
-- ============================================================
CREATE TABLE IF NOT EXISTS admins (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    username      VARCHAR(80)  NOT NULL UNIQUE,
    email         VARCHAR(150) NOT NULL UNIQUE,
    password_hash VARCHAR(256) NOT NULL,
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================
-- USER LOGIN LOGS TABLE (IP + action tracking)
-- ============================================================
CREATE TABLE IF NOT EXISTS login_logs (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    user_id    INT NOT NULL,
    ip_address VARCHAR(64),
    user_agent VARCHAR(512),
    action     ENUM('register','login','logout') DEFAULT 'login',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- ============================================================
-- PASSWORD RESET TOKENS TABLE
-- ============================================================
CREATE TABLE IF NOT EXISTS password_reset_tokens (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    user_id    INT NOT NULL,
    token      VARCHAR(128) NOT NULL UNIQUE,
    expires_at DATETIME NOT NULL,
    used       TINYINT(1) DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- ============================================================
-- SEED DEFAULT ADMIN (change password after first login)
-- Default: username=admin  password=admin123
-- ============================================================
-- Run this in Python to get your hash:
--   from werkzeug.security import generate_password_hash
--   print(generate_password_hash('admin123'))
-- Then INSERT:
-- INSERT IGNORE INTO admins (username, email, password_hash) VALUES ('admin','admin@portfoliogen.com','<paste_hash_here>');
