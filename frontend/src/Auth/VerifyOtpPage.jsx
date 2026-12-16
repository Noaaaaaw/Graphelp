import { useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { useToast } from "../components/Toast";
import { getApiUrl } from "../config/api";
import AuthBackdrop from "../components/AuthBackdrop";
import "../style/auth.css";

function VerifyOtpPage() {
    const { t } = useTranslation();
    const navigate = useNavigate();
    const location = useLocation();
    const toast = useToast();

    const registerData = location.state?.registerData;

    const [otp, setOtp] = useState("");
    const [errorMessage, setErrorMessage] = useState("");
    const [isLoading, setIsLoading] = useState(false);

    if (!registerData) {
        return (
            <AuthBackdrop>
                <div className="login-card" style={{ textAlign: "center" }}>
                    <h1 className="login-logo">Graphelp_</h1>
                    <p style={{ color: "#fca5a5", margin: "20px 0" }}>
                        {t("auth.dataNotFound")}
                    </p>
                    <button className="login-button" onClick={() => navigate("/register")}>
                        {t("auth.backToRegister")}
                    </button>
                </div>
            </AuthBackdrop>
        );
    }

    const handleVerifyOtp = async (e) => {
        e.preventDefault();
        setErrorMessage("");
        setIsLoading(true);

        try {
            const response = await fetch(getApiUrl(`/register-with-otp?otp=${encodeURIComponent(otp)}`), {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify(registerData),
            });

            const data = await response.json();

            if (response.ok) {
                toast.success(t("auth.registerSuccess"));
                navigate("/login");
            } else {
                setErrorMessage(data.detail || t("auth.otpInvalid"));
            }
        } catch (error) {
            console.error("Error verify OTP:", error);
            setErrorMessage(t("auth.serverError"));
        } finally {
            setIsLoading(false);
        }
    };

    return (
        <AuthBackdrop>
            <form className="login-card" onSubmit={handleVerifyOtp}>
                <h1 className="login-logo" style={{ fontSize: "28px" }}>{t("auth.verifyOtpTitle")}</h1>
                <p className="login-subtitle" style={{ fontSize: "14px", marginTop: "6px" }}>
                    {t("auth.otpSentTo")} <br />
                    <strong style={{ color: "#ffffff" }}>{registerData.email}</strong>
                </p>

                {errorMessage && (
                    <p style={{ color: "#fca5a5", fontSize: "14px", textAlign: "center", marginTop: "10px" }}>
                        {errorMessage}
                    </p>
                )}

                <div className="login-field" style={{ marginTop: "24px" }}>
                    <label htmlFor="otp">{t("auth.verifyOtpTitle")}</label>
                    <input
                        id="otp"
                        type="text"
                        placeholder={t("auth.otpPlaceholder")}
                        value={otp}
                        onChange={(e) => setOtp(e.target.value)}
                        maxLength={6}
                        style={{ textAlign: "center", letterSpacing: "2px", fontSize: "16px" }}
                        required
                    />
                </div>

                <button type="submit" className="login-button" disabled={isLoading} style={{ marginTop: "20px" }}>
                    {isLoading ? t("auth.verifying") : t("auth.verifyBtn")}
                </button>
            </form>
        </AuthBackdrop>
    );
}

export default VerifyOtpPage;
