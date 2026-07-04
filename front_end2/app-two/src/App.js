 

import React, { useEffect, useState } from 'react';
import userManager from './AuthService';

function App() {
  const [user, setUser] = useState(null);

  useEffect(() => {

    // Handle redirect callback from Zitadel
    if (window.location.search.includes('code=')) {

      userManager.signinRedirectCallback()
        .then((loggedInUser) => {

          setUser(loggedInUser);
          console.log(loggedInUser);

          // Remove auth params from URL
          window.history.replaceState(
            {},
            document.title,
            window.location.pathname
          );

        })
        .catch((error) => {
          console.error("OIDC callback error:", error);
        });

    } else {

      console.log("Clearing local cache...");

      userManager.removeUser()
        .then(() => {

          console.log("Redirecting to Zitadel...");

          userManager.signinRedirect();

        })
        .catch((error) => {

          console.error("Error removing user:", error);

          userManager.signinRedirect();

        });

    }

  }, []);

  // Loading screen
  if (!user) {
    return (
      <div
        style={{
          textAlign: 'center',
          marginTop: '100px',
          fontSize: '20px',
          color: '#4f46e5',
          fontWeight: 'bold'
        }}
      >
        Redirecting to authentication...
      </div>
    );
  }

  return (
    <div
      style={{
        maxWidth: '500px',
        margin: '100px auto',
        padding: '30px',
        border: '2px solid #4f46e5',
        borderRadius: '12px',
        fontFamily: 'sans-serif',
        textAlign: 'center',
        boxShadow: '0 4px 12px rgba(0,0,0,0.1)'
      }}
    >
      <h1 style={{ color: '#4f46e5' }}>
        Resume Builder App (Port 3001)
      </h1>

      <h3>
        Welcome, {user.profile.name}!
      </h3>

      <p>
        Logged in email: {user.profile.email}
      </p>

      <button
        onClick={() => userManager.signoutRedirect()}
        style={{
          padding: '12px 24px',
          background: '#4f46e5',
          color: 'white',
          border: 'none',
          borderRadius: '6px',
          cursor: 'pointer',
          fontWeight: 'bold',
          marginTop: '20px'
        }}
      >
        Logout from App 2
      </button>
    </div>
  );
}

export default App;