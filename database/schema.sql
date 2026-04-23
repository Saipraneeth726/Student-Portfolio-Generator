-- ============================================================
-- Student Portfolio Generator — Database Schema
-- Portfolio-focused (NOT resume-focused)
-- MySQL 8.0+
-- ============================================================
-- ============================================================
-- Student Portfolio Generator — Database Schema (FIXED)
-- Clean reset version
-- MySQL 8.0+
-- ============================================================

-- 🔥 Drop and recreate DB (ensures no old schema issues)
DROP DATABASE IF EXISTS student_portfolio_db;

CREATE DATABASE student_portfolio_db
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

USE student_portfolio_db;

-- ============================================================
-- USERS TABLE
-- ============================================================
CREATE TABLE users (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    full_name       VARCHAR(150) NOT NULL,
    username        VARCHAR(80)  NOT NULL UNIQUE,
    email           VARCHAR(150) NOT NULL UNIQUE,
    password_hash   VARCHAR(256) NOT NULL,
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================
-- TEMPLATES TABLE (FIXED: includes template_file)
-- ============================================================
CREATE TABLE templates (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    template_name   VARCHAR(100) NOT NULL,
    template_file   VARCHAR(100) NOT NULL,
    preview_image   VARCHAR(200),
    category        ENUM('minimal','bento-dark','bento-sage') NOT NULL DEFAULT 'minimal',
    is_active       TINYINT(1) DEFAULT 1
);

-- ============================================================
-- PORTFOLIOS TABLE
-- ============================================================
CREATE TABLE portfolios (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    user_id         INT NOT NULL,
    title           VARCHAR(200) NOT NULL,
    template_id     INT DEFAULT 1,

    -- Personal branding
    display_name    VARCHAR(150),
    tagline         VARCHAR(200),
    bio             TEXT,
    location        VARCHAR(100),
    availability    ENUM('available','busy','not_available') DEFAULT 'available',
    profile_photo   VARCHAR(300),

    -- Contact & socials
    contact_email   VARCHAR(150),
    github_url      VARCHAR(300),
    linkedin_url    VARCHAR(300),
    twitter_url     VARCHAR(300),
    website_url     VARCHAR(300),

    -- Tech stack
    tech_stack      TEXT,

    -- Stats
    years_exp       VARCHAR(10),
    projects_count  VARCHAR(10),

    -- Quote
    quote           TEXT,

    -- Status
    is_finalized    TINYINT(1) DEFAULT 0,
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id)
        REFERENCES users(id)
        ON DELETE CASCADE,

    FOREIGN KEY (template_id)
        REFERENCES templates(id)
        ON DELETE SET NULL
);

-- ============================================================
-- PROJECTS TABLE
-- ============================================================
CREATE TABLE projects (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    portfolio_id    INT NOT NULL,
    title           VARCHAR(200) NOT NULL,
    description     TEXT,
    tech_tags       TEXT,
    live_url        VARCHAR(300),
    github_url      VARCHAR(300),
    year            VARCHAR(10),
    is_featured     TINYINT(1) DEFAULT 0,
    sort_order      INT DEFAULT 0,
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (portfolio_id)
        REFERENCES portfolios(id)
        ON DELETE CASCADE
);

-- ============================================================
-- PROJECT IMAGES TABLE
-- ============================================================
CREATE TABLE project_images (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    project_id      INT NOT NULL,
    image_path      VARCHAR(300) NOT NULL,
    is_primary      TINYINT(1) DEFAULT 0,
    sort_order      INT DEFAULT 0,

    FOREIGN KEY (project_id)
        REFERENCES projects(id)
        ON DELETE CASCADE
);

-- ============================================================
-- SEED TEMPLATES (NOW WORKS ✅)
-- ============================================================
INSERT INTO templates (template_name, template_file, preview_image, category, is_active) VALUES
('Minimal Elegant',  'template1.html', 'preview1.png', 'minimal',     1),
('Bento Dark',       'template2.html', 'preview2.png', 'bento-dark',  1),
('Bento Sage Green', 'template3.html', 'preview3.png', 'bento-sage',  1);


-- ============================================================
-- PORTFOLIOS TABLE
-- Core portfolio branding data
-- ============================================================
