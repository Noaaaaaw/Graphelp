import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { useToast } from "../components/Toast";
import { getApiUrl } from "../config/api";
import AuthBackdrop from "../components/AuthBackdrop";
import "../style/auth.css";

function LoginPage() {
    const { t } = useTranslation();
    const navigate = useNavigate();
    const toast = useToast();
    const [showPassword, setShowPassword] = useState(false);

    const [username, setUsername] = useState("");
    const [password, setPassword] = useState("");
    const [isLoading, setIsLoading] = useState(false);

    const handleLogin = async (e) => {
        e.preventDefault();
        setIsLoading(true);

        const formData = new URLSearchParams();
        formData.append("username", username);
        formData.append("password", password);

        try {
            const response = await fetch(getApiUrl("/login"), {
                method: "POST",
                headers: {
                    "Content-Type": "application/x-www-form-urlencoded",
                },
                body: formData,
            });

            const data = await response.json();

            if (response.ok) {
                if (data.access_token) {
                    localStorage.setItem("token", data.access_token);
                }
                localStorage.setItem("user", JSON.stringify(data.user || data));
                toast.success(t("auth.loginSuccess"));
                navigate("/");
            } else {
                if (typeof data.detail === "string") {
                    toast.error(data.detail);
                } else if (Array.isArray(data.detail)) {
                    toast.error(data.detail[0]?.msg || t("auth.loginFailed"));
                } else {
                    toast.error(t("auth.loginFailed"));
                }
            }
        } catch (error) {
            console.error("Error login:", error);
            toast.error(t("auth.serverError"));
        } finally {
            setIsLoading(false);
        }
    };

    return (
        <AuthBackdrop>
            <form className="login-card" onSubmit={handleLogin}>
                <h1 className="login-logo">Graphelp_</h1>
                <p className="login-subtitle">{t("auth.loginSubtitle")}</p>

                <div className="login-field">
                    <label htmlFor="username">{t("auth.username")}</label>
                    <input
                        id="username"
                        type="text"
                        autoComplete="username"
                        value={username}
                        onChange={(e) => setUsername(e.target.value)}
                        required
                    />
                </div>

                <div className="login-field">
                    <label htmlFor="password">{t("auth.password")}</label>
                    <div className="password-wrapper">
                        <input
                            id="password"
                            type={showPassword ? "text" : "password"}
                            autoComplete="current-password"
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

                <div className="login-options" style={{ justifyContent: "flex-end" }}>
                    <Link to="/forgot-password">{t("auth.forgotPassword")}</Link>
                </div>

                <button type="submit" className="login-button" disabled={isLoading}>
                    {isLoading ? t("auth.loggingIn") : t("auth.loginBtn")}
                </button>

                <div className="register-text">
                    <span>{t("auth.noAccount")}</span>
                    <Link to="/register">{t("auth.registerLink")}</Link>
                </div>
            </form>
        </AuthBackdrop>
    );
}

export default LoginPage;
