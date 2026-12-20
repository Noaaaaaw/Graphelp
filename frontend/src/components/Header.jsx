import { useEffect, useState, useRef } from "react";
import { useNavigate } from "react-router-dom";
import logo from "../assets/Graphelp.png";
import { useTranslation } from "react-i18next";
import LanguageSwitcher from "./LanguageSwitcher";

function Header({ isMenuOpen, onToggleMenu }) {
    const { t } = useTranslation();
    const navigate = useNavigate();
    const [user, setUser] = useState(null);
    const [isDropdownOpen, setIsDropdownOpen] = useState(false);
    const dropdownRef = useRef(null);

    useEffect(() => {
        const checkUser = () => {
            const savedUser = localStorage.getItem("user");
            setUser(savedUser ? JSON.parse(savedUser) : null);
        };

        checkUser();
        window.addEventListener("storage", checkUser);

        const handleClickOutside = (event) => {
            if (dropdownRef.current && !dropdownRef.current.contains(event.target)) {
                setIsDropdownOpen(false);
            }
        };
        document.addEventListener("mousedown", handleClickOutside);

        return () => {
            window.removeEventListener("storage", checkUser);
            document.removeEventListener("mousedown", handleClickOutside);
        };
    }, []);

    const handleLogout = () => {
        localStorage.removeItem("user");
        localStorage.removeItem("token");
        setUser(null);
        setIsDropdownOpen(false);
        navigate("/login");
    };

    return (
        <header className="header header-bar">
            <div className="logo header-logo">
                <img src={logo} alt="Graphelp logo" className="logo-img" />
                Graphelp_
            </div>

            <div className="header-actions">
                {/* Profile khusus Desktop */}
                {user && (
                    <div className="desktop-profile" ref={dropdownRef} style={{ position: "relative" }}>
                        <button
                            type="button"
                            className="header-avatar-btn"
                            onClick={() => setIsDropdownOpen(!isDropdownOpen)}
                            title={user.username}
                            aria-label={user.username}
                            aria-expanded={isDropdownOpen}
                        >
                            {user.username.charAt(0)}
                        </button>

                        {/* Pop-up Dropdown Desktop */}
                        {isDropdownOpen && (
                            <div className="header-dropdown">
                                <p className="header-dropdown-name">
                                    {t("profile.greeting", { name: user.username })}
                                </p>

                                <LanguageSwitcher />

                                <button
                                    type="button"
                                    className="header-logout-btn"
                                    onClick={handleLogout}
                                >
                                    {t("profile.logout")}
                                </button>
                            </div>
                        )}
                    </div>
                )}

                <button
                    type="button"
                    className={`hamburger ${isMenuOpen ? "active" : ""}`}
                    onClick={onToggleMenu}
                    aria-label="Toggle menu"
                    aria-expanded={isMenuOpen}
                >
                    <span></span>
                    <span></span>
                    <span></span>
                </button>
            </div>
        </header>
    );
}

export default Header;