-- Gig Works Platform Database Schema
-- MySQL Workbench Compatible

-- Create Database
CREATE DATABASE IF NOT EXISTS gigworks_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE gigworks_db;

-- Users Table
CREATE TABLE users (
    user_id INT PRIMARY KEY AUTO_INCREMENT,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    phone VARCHAR(15) UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    user_type ENUM('worker', 'client') NOT NULL,
    is_verified BOOLEAN DEFAULT FALSE,
    profile_photo VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP NULL,
    is_active BOOLEAN DEFAULT TRUE,
    INDEX idx_email (email),
    INDEX idx_user_type (user_type),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Worker Profiles
CREATE TABLE worker_profiles (
    worker_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT UNIQUE,
    bio TEXT,
    skills JSON,
    experience_years INT,
    education VARCHAR(255),
    availability_calendar JSON,
    location VARCHAR(255),
    latitude DECIMAL(10, 8),
    longitude DECIMAL(11, 8),
    hourly_rate DECIMAL(10, 2),
    total_jobs_completed INT DEFAULT 0,
    average_rating DECIMAL(3, 2) DEFAULT 0.00,
    documents JSON,
    bank_details JSON,
    portfolio JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    INDEX idx_location (latitude, longitude),
    INDEX idx_rating (average_rating)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Client Profiles
CREATE TABLE client_profiles (
    client_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT UNIQUE,
    company_name VARCHAR(200),
    industry VARCHAR(100),
    business_registration VARCHAR(100),
    company_logo VARCHAR(255),
    address TEXT,
    total_jobs_posted INT DEFAULT 0,
    average_rating DECIMAL(3, 2) DEFAULT 0.00,
    verification_status ENUM('pending', 'verified', 'rejected') DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    INDEX idx_verification (verification_status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Jobs Table
CREATE TABLE jobs (
    job_id INT PRIMARY KEY AUTO_INCREMENT,
    client_id INT,
    job_title VARCHAR(200) NOT NULL,
    job_category VARCHAR(100),
    description TEXT,
    required_skills JSON,
    location_text VARCHAR(255),
    location_lat DECIMAL(10, 8),
    location_lng DECIMAL(11, 8),
    workers_needed INT DEFAULT 1,
    start_date DATE,
    end_date DATE,
    start_time TIME,
    end_time TIME,
    payment_amount DECIMAL(10, 2),
    payment_type ENUM('hourly', 'daily', 'total'),
    status ENUM('open', 'in_progress', 'completed', 'cancelled') DEFAULT 'open',
    special_requirements TEXT,
    photos JSON,
    is_draft BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (client_id) REFERENCES client_profiles(client_id) ON DELETE CASCADE,
    INDEX idx_status (status),
    INDEX idx_location (location_lat, location_lng),
    INDEX idx_category (job_category),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Job Applications
CREATE TABLE job_applications (
    application_id INT PRIMARY KEY AUTO_INCREMENT,
    job_id INT,
    worker_id INT,
    cover_message TEXT,
    application_status ENUM('pending', 'accepted', 'rejected', 'completed') DEFAULT 'pending',
    applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (job_id) REFERENCES jobs(job_id) ON DELETE CASCADE,
    FOREIGN KEY (worker_id) REFERENCES worker_profiles(worker_id) ON DELETE CASCADE,
    UNIQUE KEY unique_application (job_id, worker_id),
    INDEX idx_status (application_status),
    INDEX idx_worker (worker_id),
    INDEX idx_job (job_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Chat Messages
CREATE TABLE chat_messages (
    message_id INT PRIMARY KEY AUTO_INCREMENT,
    sender_id INT,
    receiver_id INT,
    job_id INT,
    message_text TEXT,
    attachment_url VARCHAR(255),
    attachment_type VARCHAR(50),
    is_read BOOLEAN DEFAULT FALSE,
    sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (sender_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (receiver_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (job_id) REFERENCES jobs(job_id) ON DELETE SET NULL,
    INDEX idx_conversation (sender_id, receiver_id),
    INDEX idx_sent_at (sent_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Payments/Transactions
CREATE TABLE transactions (
    transaction_id INT PRIMARY KEY AUTO_INCREMENT,
    job_id INT,
    client_id INT,
    worker_id INT,
    amount DECIMAL(10, 2),
    platform_commission DECIMAL(10, 2),
    payment_method VARCHAR(50),
    transaction_status ENUM('pending', 'completed', 'failed', 'refunded') DEFAULT 'pending',
    payment_gateway_ref VARCHAR(255),
    invoice_url VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP NULL,
    FOREIGN KEY (job_id) REFERENCES jobs(job_id) ON DELETE SET NULL,
    FOREIGN KEY (client_id) REFERENCES client_profiles(client_id) ON DELETE SET NULL,
    FOREIGN KEY (worker_id) REFERENCES worker_profiles(worker_id) ON DELETE SET NULL,
    INDEX idx_status (transaction_status),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Reviews/Ratings
CREATE TABLE reviews (
    review_id INT PRIMARY KEY AUTO_INCREMENT,
    job_id INT,
    reviewer_id INT,
    reviewee_id INT,
    rating INT CHECK (rating BETWEEN 1 AND 5),
    review_text TEXT,
    punctuality_rating INT CHECK (punctuality_rating BETWEEN 1 AND 5),
    quality_rating INT CHECK (quality_rating BETWEEN 1 AND 5),
    communication_rating INT CHECK (communication_rating BETWEEN 1 AND 5),
    professionalism_rating INT CHECK (professionalism_rating BETWEEN 1 AND 5),
    is_moderated BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (job_id) REFERENCES jobs(job_id) ON DELETE CASCADE,
    FOREIGN KEY (reviewer_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (reviewee_id) REFERENCES users(user_id) ON DELETE CASCADE,
    UNIQUE KEY unique_review (job_id, reviewer_id, reviewee_id),
    INDEX idx_reviewee (reviewee_id),
    INDEX idx_rating (rating)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Notifications
CREATE TABLE notifications (
    notification_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT,
    notification_type VARCHAR(50),
    title VARCHAR(200),
    message TEXT,
    related_id INT,
    is_read BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    INDEX idx_user_unread (user_id, is_read),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Admin Users
CREATE TABLE admin_users (
    admin_id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(100),
    email VARCHAR(100),
    last_login TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_username (username)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Admin Activity Logs
CREATE TABLE admin_logs (
    log_id INT PRIMARY KEY AUTO_INCREMENT,
    admin_id INT,
    action_type VARCHAR(100),
    action_details TEXT,
    ip_address VARCHAR(45),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (admin_id) REFERENCES admin_users(admin_id) ON DELETE SET NULL,
    INDEX idx_admin (admin_id),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Saved Jobs (Bookmarks)
CREATE TABLE saved_jobs (
    saved_id INT PRIMARY KEY AUTO_INCREMENT,
    worker_id INT,
    job_id INT,
    saved_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (worker_id) REFERENCES worker_profiles(worker_id) ON DELETE CASCADE,
    FOREIGN KEY (job_id) REFERENCES jobs(job_id) ON DELETE CASCADE,
    UNIQUE KEY unique_saved (worker_id, job_id),
    INDEX idx_worker (worker_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Reported Content
CREATE TABLE reports (
    report_id INT PRIMARY KEY AUTO_INCREMENT,
    reporter_id INT,
    reported_user_id INT,
    reported_job_id INT,
    report_reason VARCHAR(255),
    report_description TEXT,
    status ENUM('pending', 'reviewed', 'resolved') DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    resolved_at TIMESTAMP NULL,
    FOREIGN KEY (reporter_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (reported_user_id) REFERENCES users(user_id) ON DELETE SET NULL,
    FOREIGN KEY (reported_job_id) REFERENCES jobs(job_id) ON DELETE SET NULL,
    INDEX idx_status (status),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Skill Endorsements
CREATE TABLE skill_endorsements (
    endorsement_id INT PRIMARY KEY AUTO_INCREMENT,
    worker_id INT,
    endorser_id INT,
    skill_name VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (worker_id) REFERENCES worker_profiles(worker_id) ON DELETE CASCADE,
    FOREIGN KEY (endorser_id) REFERENCES users(user_id) ON DELETE CASCADE,
    UNIQUE KEY unique_endorsement (worker_id, endorser_id, skill_name),
    INDEX idx_worker (worker_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Contact Form Submissions
CREATE TABLE contact_submissions (
    submission_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL,
    phone VARCHAR(15),
    subject VARCHAR(200),
    message TEXT NOT NULL,
    status ENUM('new', 'in_progress', 'resolved') DEFAULT 'new',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_status (status),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Newsletter Subscriptions
CREATE TABLE newsletter_subscriptions (
    subscription_id INT PRIMARY KEY AUTO_INCREMENT,
    email VARCHAR(100) UNIQUE NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    subscribed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    unsubscribed_at TIMESTAMP NULL,
    INDEX idx_email (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Platform Statistics (for live counter)
CREATE TABLE platform_stats (
    stat_id INT PRIMARY KEY AUTO_INCREMENT,
    total_users INT DEFAULT 0,
    total_workers INT DEFAULT 0,
    total_clients INT DEFAULT 0,
    total_jobs_posted INT DEFAULT 0,
    total_jobs_completed INT DEFAULT 0,
    total_earnings_disbursed DECIMAL(15, 2) DEFAULT 0.00,
    success_rate DECIMAL(5, 2) DEFAULT 0.00,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Insert initial platform stats
INSERT INTO platform_stats (stat_id) VALUES (1);

-- Insert default admin user (password: Admin@123 - should be changed in production)
-- Password hash generated using bcrypt
INSERT INTO admin_users (username, password_hash, full_name, email) 
VALUES ('admin', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5aqaJYvzYZHQm', 'Platform Administrator', 'admin@gigworks.com');

-- Create views for analytics

-- View: Active Jobs Count
CREATE VIEW v_active_jobs AS
SELECT COUNT(*) as active_jobs_count
FROM jobs
WHERE status = 'open' AND is_draft = FALSE;

-- View: User Growth by Month
CREATE VIEW v_user_growth AS
SELECT 
    DATE_FORMAT(created_at, '%Y-%m') as month,
    user_type,
    COUNT(*) as user_count
FROM users
GROUP BY DATE_FORMAT(created_at, '%Y-%m'), user_type
ORDER BY month DESC;

-- View: Top Rated Workers
CREATE VIEW v_top_workers AS
SELECT 
    w.worker_id,
    u.full_name,
    u.profile_photo,
    w.average_rating,
    w.total_jobs_completed,
    w.location
FROM worker_profiles w
JOIN users u ON w.user_id = u.user_id
WHERE w.average_rating >= 4.0 AND w.total_jobs_completed > 0
ORDER BY w.average_rating DESC, w.total_jobs_completed DESC
LIMIT 10;

-- View: Recent Transactions
CREATE VIEW v_recent_transactions AS
SELECT 
    t.transaction_id,
    t.amount,
    t.platform_commission,
    t.transaction_status,
    t.created_at,
    j.job_title,
    u1.full_name as client_name,
    u2.full_name as worker_name
FROM transactions t
LEFT JOIN jobs j ON t.job_id = j.job_id
LEFT JOIN client_profiles c ON t.client_id = c.client_id
LEFT JOIN worker_profiles w ON t.worker_id = w.worker_id
LEFT JOIN users u1 ON c.user_id = u1.user_id
LEFT JOIN users u2 ON w.user_id = u2.user_id
ORDER BY t.created_at DESC
LIMIT 50;

-- Stored Procedure: Update Platform Statistics
DELIMITER //
CREATE PROCEDURE update_platform_stats()
BEGIN
    UPDATE platform_stats
    SET 
        total_users = (SELECT COUNT(*) FROM users WHERE is_active = TRUE),
        total_workers = (SELECT COUNT(*) FROM worker_profiles),
        total_clients = (SELECT COUNT(*) FROM client_profiles),
        total_jobs_posted = (SELECT COUNT(*) FROM jobs WHERE is_draft = FALSE),
        total_jobs_completed = (SELECT COUNT(*) FROM jobs WHERE status = 'completed'),
        total_earnings_disbursed = (SELECT COALESCE(SUM(amount - platform_commission), 0) FROM transactions WHERE transaction_status = 'completed'),
        success_rate = (
            SELECT CASE 
                WHEN COUNT(*) > 0 THEN (SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) / COUNT(*)) * 100
                ELSE 0 
            END
            FROM jobs WHERE is_draft = FALSE
        )
    WHERE stat_id = 1;
END //
DELIMITER ;

-- Trigger: Update worker average rating after new review
DELIMITER //
CREATE TRIGGER update_worker_rating AFTER INSERT ON reviews
FOR EACH ROW
BEGIN
    DECLARE avg_rating DECIMAL(3,2);
    
    IF NEW.reviewee_id IN (SELECT user_id FROM worker_profiles) THEN
        SELECT AVG(rating) INTO avg_rating
        FROM reviews
        WHERE reviewee_id = NEW.reviewee_id;
        
        UPDATE worker_profiles
        SET average_rating = avg_rating
        WHERE user_id = NEW.reviewee_id;
    END IF;
END //
DELIMITER ;

-- Trigger: Update client average rating after new review
DELIMITER //
CREATE TRIGGER update_client_rating AFTER INSERT ON reviews
FOR EACH ROW
BEGIN
    DECLARE avg_rating DECIMAL(3,2);
    
    IF NEW.reviewee_id IN (SELECT user_id FROM client_profiles) THEN
        SELECT AVG(rating) INTO avg_rating
        FROM reviews
        WHERE reviewee_id = NEW.reviewee_id;
        
        UPDATE client_profiles
        SET average_rating = avg_rating
        WHERE user_id = NEW.reviewee_id;
    END IF;
END //
DELIMITER ;

-- Trigger: Increment job completion count for worker
DELIMITER //
CREATE TRIGGER increment_worker_jobs AFTER UPDATE ON job_applications
FOR EACH ROW
BEGIN
    IF NEW.application_status = 'completed' AND OLD.application_status != 'completed' THEN
        UPDATE worker_profiles
        SET total_jobs_completed = total_jobs_completed + 1
        WHERE worker_id = NEW.worker_id;
    END IF;
END //
DELIMITER ;

-- Indexes for performance optimization
CREATE INDEX idx_jobs_composite ON jobs(status, job_category, created_at);
CREATE INDEX idx_applications_composite ON job_applications(worker_id, application_status);
CREATE INDEX idx_messages_composite ON chat_messages(sender_id, receiver_id, sent_at);

-- Full-text search indexes
ALTER TABLE jobs ADD FULLTEXT INDEX ft_job_search (job_title, description);
ALTER TABLE worker_profiles ADD FULLTEXT INDEX ft_worker_search (bio);

COMMIT;
