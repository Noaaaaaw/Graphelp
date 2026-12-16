import { useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import { useTranslation } from "react-i18next";
import AuthBackdrop from "../components/AuthBackdrop";
import "../style/auth.css";

function VerifyOtpForgotPage() {
    const { t } = useTranslation();
    const navigate = useNavigate();
    const location = useLocation();
    const email = location.state?.email;

    const [otp, setOtp] = useState("");
    const [errorMessage, setErrorMessage] = useState("");

    if (!email) {
        return (
            <AuthBackdrop>
                <div className="login-card" style={{ textAlign: "center" }}>
                    <h1 className="login-logo">Graphelp_</h1>
                    <p style={{ color: "#fca5a5", margin: "20px 0" }}>
                        {t("auth.dataNotFound")}
                    </p>
                    <button className="login-button" onClick={() => navigate("/forgot-password")}>
                        {t("auth.backToLogin")}
                    </button>
                </div>
            </AuthBackdrop>
        );
    }

    const handleVerify = (e) => {
        e.preventDefault();
        setErrorMessage("");

        if (otp.length < 6) {
            setErrorMessage(t("auth.otpPlaceholder"));
            return;
        }

        navigate("/forgot-password/reset", { state: { email, otp } });
    };

    return (
        <AuthBackdrop>
            <form className="login-card" onSubmit={handleVerify}>
                <h1 className="login-logo" style={{ fontSize: "28px" }}>{t("auth.verifyOtpTitle")}</h1>
                <p className="login-subtitle" style={{ fontSize: "14px", marginTop: "6px" }}>
                    {t("auth.otpSentTo")} <br />
                    <strong style={{ color: "#ffffff" }}>{email}</strong>
                </p>

                {errorMessage && (
                    <p style={{ color: "#fca5a5", fontSize: "14px", textAlign: "center", marginTop: "10px" }}>
                        {errorMessage}
                    </p>
                )}

                <div className="login-field" style={{ marginTop: "24px" }}>
                    <label htmlFor="otpForgot">{t("auth.verifyOtpTitle")}</label>
                    <input
                        id="otpForgot"
                        type="text"
                        placeholder={t("auth.otpPlaceholder")}
                        value={otp}
                        onChange={(e) => setOtp(e.target.value)}
                        maxLength={6}
                        style={{ textAlign: "center", letterSpacing: "2px", fontSize: "16px" }}
                        required
                    />
                </div>

                <button type="submit" className="login-button" style={{ marginTop: "20px" }}>
                    {t("auth.verifyBtn")}
                </button>
            </form>
        </AuthBackdrop>
    );
}

export default VerifyOtpForgotPage;
