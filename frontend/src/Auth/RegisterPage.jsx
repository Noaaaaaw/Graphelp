import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { getApiUrl } from "../config/api";
import AuthBackdrop from "../components/AuthBackdrop";
import "../style/auth.css";

function RegisterPage() {
    const { t } = useTranslation();
    const navigate = useNavigate();
    const [role, setRole] = useState("public");
    const [showPassword, setShowPassword] = useState(false);
    const [showConfirmPassword, setShowConfirmPassword] = useState(false);

    // State Input Form
    const [username, setUsername] = useState("");
    const [email, setEmail] = useState("");
    const [schoolName, setSchoolName] = useState("");
    const [schoolEmail, setSchoolEmail] = useState("");
    const [teacherId, setTeacherId] = useState("");
    const [password, setPassword] = useState("");
    const [confirmPassword, setConfirmPassword] = useState("");

    const [errorMessage, setErrorMessage] = useState("");
    const [isLoading, setIsLoading] = useState(false);

    const handleRegisterStepOne = async (e) => {
        e.preventDefault();
        setErrorMessage("");

        if (password !== confirmPassword) {
            setErrorMessage(t("auth.passwordMismatch"));
            return;
        }

        setIsLoading(true);

        const registerData = {
            username,
            email,
            password,
            role,
            school_name: role === "guru" ? schoolName : null,
            school_email: role === "guru" ? schoolEmail : null,
            bukti_path: role === "guru" ? teacherId : null,
        };

        try {
            // Kirim OTP ke email
            const response = await fetch(getApiUrl("/send-otp-register"), {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ email }),
            });

            const data = await response.json();

            if (response.ok) {
                // Pindah ke halaman Verifikasi OTP & bawa data registrasi
                navigate("/verify-otp", { state: { registerData } });
            } else {
                setErrorMessage(data.detail || t("auth.otpSendFailed"));
            }
        } catch (error) {
            console.error("Error register step 1:", error);
            setErrorMessage(t("auth.serverError"));
        } finally {
            setIsLoading(false);
        }
    };

    return (
        <AuthBackdrop>
            <form className="login-card" onSubmit={handleRegisterStepOne}>
                <h1 className="login-logo">Graphelp_</h1>
                <p className="login-subtitle">{t("auth.registerSubtitle")}</p>

                {errorMessage && (
                    <p style={{ color: "#fca5a5", fontSize: "14px", textAlign: "center", marginBottom: "12px" }}>
                        {errorMessage}
                    </p>
                )}

                {/* Role selector */}
                <div className="role-select">
                    <button
                        type="button"
                        className={`role-option ${role === "public" ? "active" : ""}`}
                        onClick={() => setRole("public")}
                    >
                        {t("auth.rolePublic")}
                    </button>
                    <button
                        type="button"
                        className={`role-option ${role === "guru" ? "active" : ""}`}
                        onClick={() => setRole("guru")}
                    >
                        {t("auth.roleGuru")}
                    </button>
                </div>

                {/* Username */}
                <div className="login-field">
                    <label htmlFor="username">{t("auth.username")}</label>
                    <input
                        id="username"
                        type="text"
                        value={username}
                        onChange={(e) => setUsername(e.target.value)}
                        required
                    />
                </div>

                {/* Email */}
                <div className="login-field">
                    <label htmlFor="email">{t("auth.email")}</label>
                    <input
                        id="email"
                        type="email"
                        value={email}
                        onChange={(e) => setEmail(e.target.value)}
                        required
                    />
                </div>

                {/* Field khusus guru */}
                {role === "guru" && (
                    <>
                        <div className="login-field">
                            <label htmlFor="schoolName">{t("auth.schoolName")}</label>
                            <input
                                id="schoolName"
                                type="text"
                                value={schoolName}
                                onChange={(e) => setSchoolName(e.target.value)}
                                required
                            />
                        </div>

                        <div className="login-field">
                            <label htmlFor="schoolEmail">{t("auth.schoolEmail")}</label>
                            <input
                                id="schoolEmail"
                                type="email"
                                value={schoolEmail}
                                onChange={(e) => setSchoolEmail(e.target.value)}
                                required
                            />
                        </div>

                        <div className="login-field">
                            <label htmlFor="teacherId">{t("auth.teacherId")}</label>
                            <input
                                id="teacherId"
                                type="text"
                                placeholder={t("auth.teacherIdPlaceholder")}
                                value={teacherId}
                                onChange={(e) => setTeacherId(e.target.value)}
                                required
                            />
                        </div>
                    </>
                )}

                {/* Password */}
                <div className="login-field">
                    <label htmlFor="password">{t("auth.password")}</label>
                    <div className="password-wrapper">
                        <input
                            id="password"
                            type={showPassword ? "text" : "password"}
                            value={password}
                            onChange={(e) => setPassword(e.target.value)}
                            required
                        />
                        <button
                            type="button"
                            className="password-toggle"
                            onClick={() => setShowPassword(!showPassword)}
                            aria-label={showPassword ? t("auth.toggleHidePw") : t("auth.toggleShowPw")}
                        >
                            {showPassword ? (
                                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                                    <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8Z" />
                                    <circle cx="12" cy="12" r="3" />
                                </svg>
                            ) : (
                                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                                    <path d="M17.94 17.94A10.94 10.94 0 0 1 12 20c-7 0-11-8-11-8a21.6 21.6 0 0 1 5.06-6.06M9.9 4.24A10.4 10.4 0 0 1 12 4c7 0 11 8 11 8a21.7 21.7 0 0 1-2.16 3.19m-6.72-1.07a3 3 0 1 1-4.24-4.24" />
                                    <line x1="1" y1="1" x2="23" y2="23" />
                                </svg>
                            )}
                        </button>
                    </div>
                </div>

                {/* Confirm Password */}
                <div className="login-field">
                    <label htmlFor="confirmPassword">{t("auth.confirmPassword")}</label>
                    <div className="password-wrapper">
                        <input
                            id="confirmPassword"
                            type={showConfirmPassword ? "text" : "password"}
                            value={confirmPassword}
                            onChange={(e) => setConfirmPassword(e.target.value)}
                            required
                        />
                        <button
                            type="button"
                            className="password-toggle"
                            onClick={() => setShowConfirmPassword(!showConfirmPassword)}
                            aria-label={showConfirmPassword ? t("auth.toggleHidePw") : t("auth.toggleShowPw")}
                        >
                            {showConfirmPassword ? (
                                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                                    <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8Z" />
                                    <circle cx="12" cy="12" r="3" />
                                </svg>
                            ) : (
                                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                                    <path d="M17.94 17.94A10.94 10.94 0 0 1 12 20c-7 0-11-8-11-8a21.6 21.6 0 0 1 5.06-6.06M9.9 4.24A10.4 10.4 0 0 1 12 4c7 0 11 8 11 8a21.7 21.7 0 0 1-2.16 3.19m-6.72-1.07a3 3 0 1 1-4.24-4.24" />
                                    <line x1="1" y1="1" x2="23" y2="23" />
                                </svg>
                            )}
                        </button>
                    </div>
                </div>

                <button type="submit" className="login-button" disabled={isLoading}>
                    {isLoading ? t("auth.sendingOtp") : t("auth.registerBtn")}
                </button>

                <div className="register-text">
                    <span>{t("auth.hasAccount")}</span>
                    <Link to="/login">{t("auth.loginLink")}</Link>
                </div>
            </form>
        </AuthBackdrop>
    );
}

export default RegisterPage;
