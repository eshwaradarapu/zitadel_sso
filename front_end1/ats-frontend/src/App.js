

import React, { useEffect, useState } from 'react';
import { userManager } from './AuthService';

function App() {

  const [user, setUser] = useState(null);
  // this is for service to service communication by token exchange
  const callBackend2TokenExchange = async () => {

  try {

    const response = await fetch(
      "http://localhost:5000/call-backend-2-token-exchange",
      {
        headers: {
          Authorization: `Bearer ${user.access_token}`
        }
      }
    );

    const data = await response.json();

    console.log(data);

    alert(JSON.stringify(data, null, 2));

  } catch (error) {

    console.error(error);

  }

};

// this is for  back channel logout 

  const callSessionBackend = async () => {

  try {

    const response = await fetch(
      "http://localhost:5000/validate-session-test",
      {
        headers: {
          "X-Session-ID": user.profile.sid
        }
      }
    );

    const data = await response.json();

    console.log("Session Validation Response:");
    console.log(data);

    if (data.valid === false) {

      console.log("Session revoked");

      await userManager.removeUser();

      await userManager.signinRedirect();

      return;
    }

    alert(JSON.stringify(data, null, 2));

  } catch (error) {

    console.error(
      "Session Validation Error:",
      error
    );

  }

};

// this is for logout detection  for backend
  const callBackend = async () => {

    try {

      const response = await fetch(
        "http://localhost:5000/profile",
        {
          headers: {
            Authorization: `Bearer ${user.access_token}`
          }
        }
      );

      if (response.status === 401) {

        console.log("Session expired");

        await userManager.removeUser();

        await userManager.signinRedirect();

        return;
      }

      const data = await response.json();

      console.log("Backend Response:");
      console.log(data);

      alert(JSON.stringify(data, null, 2));

    } catch (error) {

      console.error("Backend Error:", error);

    }

  };

  useEffect(() => {

    // Handle redirect callback
    if (window.location.search.includes("code=")) {

      userManager
        .signinRedirectCallback()
        .then((loggedInUser) => {

          console.log("===== LOGIN SUCCESS =====");

          console.log("Access Token:");
          console.log(loggedInUser.access_token);

          console.log("ID Token:");
          console.log(loggedInUser.id_token);

          console.log("User:");
          console.log(loggedInUser);

          setUser(loggedInUser);

          window.history.replaceState(
            {},
            document.title,
            window.location.pathname
          );

        })
        .catch((error) => {

          console.error(
            "OIDC callback error:",
            error
          );

        });

    }

    // Normal page load
   else {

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

  const logout = async () => {

    try {

      await userManager.signoutRedirect();

    }

    catch (error) {

      console.error(error);

    }

  };

  if (!user) {

    return (
      <div
        style={{
          textAlign: "center",
          marginTop: "100px",
          fontSize: "20px",
          color: "#4f46e5",
          fontWeight: "bold"
        }}
      >
        Redirecting to authentication...
      </div>
    );

  }

  return (

    <div
      style={{
        maxWidth: "600px",
        margin: "100px auto",
        padding: "30px",
        border: "2px solid #4f46e5",
        borderRadius: "12px",
        fontFamily: "sans-serif",
        textAlign: "center",
        boxShadow: "0 4px 12px rgba(0,0,0,0.1)"
      }}
    >

      <h1
        style={{
          color: "#4f46e5"
        }}
      >
        ATS APP (Port 3000)
      </h1>

      <h3>
        Welcome, {user.profile.name}!
      </h3>

      <p>
        Logged in email:
        {" "}
        {user.profile.email}
      </p>

      <div
        style={{
          display: "flex",
          justifyContent: "center",
          gap: "10px",
          marginTop: "20px"
        }}
      >

        <button
          onClick={logout}
          style={{
            padding: "12px 24px",
            background: "#4f46e5",
            color: "white",
            border: "none",
            borderRadius: "6px",
            cursor: "pointer",
            fontWeight: "bold"
          }}
        >
          Logout from App 1
        </button>

        <button
          onClick={callBackend}
          style={{
            padding: "12px 24px",
            background: "green",
            color: "white",
            border: "none",
            borderRadius: "6px",
            cursor: "pointer",
            fontWeight: "bold"
          }}
        >
          Call Flask Backend
        </button>
        <button
  onClick={callSessionBackend}
  style={{
    padding: "12px 24px",
    background: "orange",
    color: "white",
    border: "none",
    borderRadius: "6px",
    cursor: "pointer",
    fontWeight: "bold"
  }}
>
  Test Session Validation
</button>
<button
  onClick={callBackend2TokenExchange}
  style={{
    padding: "12px 24px",
    background: "orange",
    color: "white",
    border: "none",
    borderRadius: "6px",
    cursor: "pointer",
    fontWeight: "bold"
  }}
>
  Token Exchange Test
</button>
      </div>

    </div>

  );

}

export default App; 