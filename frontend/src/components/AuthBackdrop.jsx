function AuthBackdrop({ children }) {
    return (
        <main className="login-page">
            <section className="login-background">
                <div className="login-star ls-1" aria-hidden="true" />
                <div className="login-star ls-3" aria-hidden="true" />
                <div className="login-star ls-6" aria-hidden="true" />
                <div className="login-star ls-9" aria-hidden="true" />
                <div className="login-star ls-12" aria-hidden="true" />
                <div className="login-star ls-16" aria-hidden="true" />
                <div className="login-star ls-20" aria-hidden="true" />
                <div className="login-star ls-24" aria-hidden="true" />

                <div className="login-moon" aria-hidden="true" />
                <div className="login-planet-deco login-planet-deco-1" aria-hidden="true" />
                <div className="login-planet-deco login-planet-deco-5" aria-hidden="true">
                    <span className="login-planet-ring" />
                </div>

                {children}
            </section>
        </main>
    );
}

export default AuthBackdrop;
