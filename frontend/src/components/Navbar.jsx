import { useEffect, useState } from "react";
import { Link, matchPath, useLocation, useNavigate } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { useToast } from "./Toast";
import LanguageSwitcher from "./LanguageSwitcher";

function BackArrowIcon() {
    return (
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
            <path d="M19 12H5" />
            <path d="m12 19-7-7 7-7" />
        </svg>
    );
}

function resolveBackTarget(pathname) {
    if (matchPath("/analyze/result", pathname)) {
        return "/analyze";
    }
    const studentDetail = matchPath("/student/:classId/siswa/:studentId", pathname);
    if (studentDetail?.params?.classId) {
        return `/student/${studentDetail.params.classId}`;
    }
    if (matchPath("/student/:classId", pathname)) {
        return "/student";
    }
    if (matchPath("/my-children/:studentId", pathname)) {
        return "/my-children";
    }
    return null;
}

function isLinkActive(pathname, href) {
    if (href === "/") return pathname === "/";
    return pathname === href || pathname.startsWith(`${href}/`);
}

function Navbar({ isMenuOpen, onCloseMenu }) {
    const { t } = useTranslation();
    const navigate = useNavigate();
    const { pathname } = useLocation();
    const toast = useToast();
    const [user, setUser] = useState(null);

    useEffect(() => {
        const checkUser = () => {
            const savedUser = localStorage.getItem("user");
            setUser(savedUser ? JSON.parse(savedUser) : null);
        };

        checkUser();
        window.addEventListener("storage", checkUser);

        return () => window.removeEventListener("storage", checkUser);
    }, []);

    const handleLogout = () => {
        localStorage.removeItem("user");
        localStorage.removeItem("token");
        setUser(null);
        onCloseMenu();
        navigate("/login");
    };

    // Handler khusus untuk navigasi Analyze agar dicek dulu status login-nya
    const handleAnalyzeClick = (e, callback) => {
        e.preventDefault();
        if (!user) {
            toast.error(t("nav.loginRequired"));
            navigate("/login");
        } else {
            navigate("/analyze");
        }
        if (callback) callback();
    };

    const links = [
        { href: "/", labelKey: "nav.home" },
        { href: "/analyze", labelKey: "nav.analyze", isProtected: true },
        ...(user?.role === "guru"
            ? [
                { href: "/student", labelKey: "nav.student" }
              ]
            : user
            ? [
                { href: "/my-children", labelKey: "nav.monitoring" }
              ]
            : []),
    ];

    const backTarget = resolveBackTarget(pathname);

    return (
        <>
            <nav className="navbar">
                {backTarget && (
                    <button
                        type="button"
                        className="navbar-back"
                        onClick={() => navigate(backTarget)}
                    >
                        <BackArrowIcon />
                        <span>{t("nav.back")}</span>
                    </button>
                )}

                <div className="navbar-links">
                    {links.map((link) => {
                        const active = isLinkActive(pathname, link.href);
                        return link.isProtected ? (
                            <a
                                key={link.href}
                                href={link.href}
                                className={active ? "active" : ""}
                                onClick={(e) => handleAnalyzeClick(e)}
                                style={{ cursor: "pointer" }}
                            >
                                {t(link.labelKey)}
                            </a>
                        ) : (
                            <Link
                                key={link.href}
                                to={link.href}
                                className={active ? "active" : ""}
                            >
                                {t(link.labelKey)}
                            </Link>
                        );
                    })}

                    {!user && (
                        <Link to="/login" className={isLinkActive(pathname, "/login") ? "active" : ""}>
                            {t("nav.login")}
                        </Link>
                    )}
                </div>
            </nav>

            <div
                className={`sidebar-overlay ${isMenuOpen ? "show" : ""}`}
                onClick={onCloseMenu}
            />

            <aside className={`sidebar ${isMenuOpen ? "open" : ""}`}>
                {/* Profil Khusus Mobile */}
                {user && (
                    <div className="mobile-profile-container">
                        <div className="mobile-avatar">
                            {user.username ? user.username.charAt(0).toUpperCase() : "U"}
                        </div>
                        <p className="mobile-username">{t("profile.greeting", { name: user.username })}</p>
                        <LanguageSwitcher />
                        <button onClick={handleLogout} className="mobile-logout-btn">
                            {t("profile.logout")}
                        </button>
                    </div>
                )}

                {/* Menu Navigasi Sidebar */}
                <div className="sidebar-links">
                    {links.map((link, i) => (
                        link.isProtected ? (
                            <a
                                key={link.href}
                                href={link.href}
                                onClick={(e) => handleAnalyzeClick(e, onCloseMenu)}
                                style={{ transitionDelay: `${i * 40}ms`, cursor: "pointer" }}
                            >
                                {t(link.labelKey)}
                            </a>
                        ) : (
                            <Link
                                key={link.href}
                                to={link.href}
                                onClick={onCloseMenu}
                                style={{ transitionDelay: `${i * 40}ms` }}
                            >
                                {t(link.labelKey)}
                            </Link>
                        )
                    ))}

                    {!user && (
                        <Link to="/login" onClick={onCloseMenu}>
                            {t("nav.login")}
                        </Link>
                    )}
                </div>
            </aside>
        </>
    );
}

export default Navbar;