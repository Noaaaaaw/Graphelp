import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { getApiUrl } from "../config/api";
import AuthBackdrop from "../components/AuthBackdrop";
import "../style/auth.css";

function ForgotPasswordPage() {
    const { t } = useTranslation();
    const navigate = useNavigate();
    const [email, setEmail] = useState("");
    const [errorMessage, setErrorMessage] = useState("");
    const [isLoading, setIsLoading] = useState(false);

    const handleSendOtp = async (e) => {
        e.preventDefault();
        setErrorMessage("");
        setIsLoading(true);

        try {
            const response = await fetch(getApiUrl("/forgot-password/send-otp"), {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ email }),
            });

            const data = await response.json();

            if (response.ok) {
                navigate("/forgot-password/verify-otp", { state: { email } });
            } else {
                setErrorMessage(data.detail || t("auth.otpSendFailed"));
            }
        } catch (error) {
            console.error("Error send OTP:", error);
            setErrorMessage(t("auth.serverError"));
        } finally {
            setIsLoading(false);
        }
    };

    return (
        <AuthBackdrop>
            <form className="login-card" onSubmit={handleSendOtp}>
                <h1 className="login-logo" style={{ fontSize: "28px" }}>{t("auth.forgotTitle")}</h1>
                <p className="login-subtitle" style={{ fontSize: "14px", marginTop: "6px" }}>
                    {t("auth.forgotSubtitle")}
                </p>

                {errorMessage && (
                    <p style={{ color: "#fca5a5", fontSize: "14px", textAlign: "center", marginTop: "10px" }}>
                        {errorMessage}
                    </p>
                )}

                <div className="login-field" style={{ marginTop: "24px" }}>
                    <label htmlFor="forgotEmail">{t("auth.email")}</label>
                    <input
                        id="forgotEmail"
                        type="email"
                        placeholder={t("auth.emailPlaceholder")}
                        value={email}
                        onChange={(e) => setEmail(e.target.value)}
                        required
                    />
                </div>

                <button type="submit" className="login-button" disabled={isLoading} style={{ marginTop: "20px" }}>
                    {isLoading ? t("auth.sendingOtp") : t("auth.sendOtpBtn")}
                </button>

                <div className="register-text" style={{ marginTop: "15px" }}>
                    <Link to="/login">{t("auth.backToLogin")}</Link>
                </div>
            </form>
        </AuthBackdrop>
    );
}

export default ForgotPasswordPage;
