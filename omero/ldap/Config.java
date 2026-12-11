import java.util.*;


import javax.security.auth.spi.LoginModule;
import javax.security.auth.Subject;
import javax.security.auth.callback.*;
import javax.security.auth.login.LoginException;


import java.security.MessageDigest;


import java.nio.charset.StandardCharsets;
import java.rmi.ServerError;
import java.sql.DriverManager;
import java.sql.PreparedStatement;
import java.sql.Connection;
import java.sql.ResultSet;


import ome.api.IAdmin;
import omero.sys.EventContext;
import ome.model.meta.Experimenter;
import ome.model.meta.ExperimenterGroup;
import ome.system.OmeroContext;


public class SqlLoginModule implements LoginModule {
    private String url = "jdbc:postgresql://localhost:5432/postgres";
    private String user = "postgres";
    private String password = "postgres";
    private String query = "SELECT u.id, u.prenom, u.nom, u.courriel, u.est_actif, u.pwd, l.nom FROM usager_usager u LEFT JOIN usager_laboratoire l ON u.laboratoire_id = l.id WHERE courriel = ?";


    private Subject subject;
    private CallbackHandler callbackHandler;
    private Map<String, ?> sharedState;
    private Map<String, ?> options;


    @Override
    public void initialize(Subject subject, CallbackHandler callbackHandler, Map<String, ?> sharedState, Map<String, ?> options) {
        this.subject = subject;
        this.callbackHandler = callbackHandler;
        this.sharedState = sharedState;
        this.options = options;
        System.out.println("[JAAS_DEBUG] init LoginModule");
    }


    @Override
    public boolean login() throws LoginException {
        if (this.callbackHandler == null) {
            throw new LoginException("Error: no CallbackHandler available");
        }

        System.out.println("get name amd pwd");
        NameCallback nameCallback = new NameCallback("username: ");
        PasswordCallback passwordCallback = new PasswordCallback("password :", false);


        String username = null;
        String input_pwd = null;


        try {
            callbackHandler.handle(new Callback[] {nameCallback, passwordCallback });
            input_pwd = new String(passwordCallback.getPassword());
            username = nameCallback.getName();
            input_pwd = hashPassword(input_pwd); // hash pwd
        } catch (Exception e) {
            throw new RuntimeException(e);
        }

        System.out.println("test root user ");
        if (username.equals("root")) {
            return false;
        }

        System.out.println("try to connect to user");
        return connect(username, input_pwd);

    }


    private boolean connect(String username, String input_pwd) {
        Connection con = null;
        PreparedStatement pstmt = null;
        ResultSet rs = null;

        try {
            Class.forName("org.postgresql.Driver");
            System.out.println("[JAAS_DEBUG] Attempting database connection...");
            con = DriverManager.getConnection(this.url, this.user, this.password);
            System.out.println("[JAAS_DEBUG] Database connection successful!");
            pstmt = con.prepareStatement(this.query);
            pstmt.setString(1, username);

            System.out.println("try execute query");
            rs = pstmt.executeQuery();

            if(rs.next()) {
                String name = rs.getString(2);
                String surname = rs.getString(3);
                String email = rs.getString(4);
                Boolean isActive = rs.getBoolean(5);
                String pwd = rs.getString(6);
                String lab = rs.getString(7);

                System.out.println("try user exist");
                if (isActive && pwd.equals(input_pwd) && input_pwd.equals(pwd)) {
                    System.out.println("user ok try to create");
                    CreateUser(name, surname, email, pwd, lab);
                    return true;
                }
            }
        } catch (Exception e) {
            System.err.println("[JAAS_ERROR] PostgreSQL JDBC Driver missing from classpath!");
            e.printStackTrace();
            return false;
        } finally {
            try { if (rs != null) rs.close(); } catch (Exception e) { /* Ignored */ }
            try { if (pstmt != null) pstmt.close(); } catch (Exception e) { /* Ignored */ }
            try { if (con != null) con.close(); } catch (Exception e) { /* Ignored */ }
        }


        return false;
    }


    private void CreateUser(String prenom, String nom, String courriel,String pwd, String labo) {
        ome.system.OmeroContext ctx = OmeroContext.getInstance("ome.client");
        IAdmin svc = (ome.api.IAdmin) ctx.getBean("ome.api.IAdmin");
        Experimenter e = null;
        ExperimenterGroup g = null;
        try {
            e = svc.lookupExperimenter(courriel);
            System.out.println("L'utilisateur existe déjà dans OMERO.");
            svc.updateExperimenterWithPassword(e, pwd);


        } catch (Exception ex2) {
            System.out.println("L'utilisateur n'existe pas dans OMERO, création en cours...");
            e = new Experimenter();
            e.setOmeName(courriel);
            e.setFirstName(prenom);
            e.setLastName(nom);
            e.setEmail(courriel);
            e.setLdap(false);


            try {
                g = svc.lookupGroup(labo);
            } catch (Exception ex) {
                g = new ExperimenterGroup();
                g.setName(labo);
                g.setLdap(false);
                g = svc.getGroup(svc.createGroup(g));
            }
            svc.createExperimenterWithPassword(e, pwd, g);
        }
    }


    private String hashPassword(String pass) throws Exception {
        MessageDigest md = MessageDigest.getInstance("SHA-256");
        byte[] hash = md.digest(pass.getBytes(StandardCharsets.UTF_8));
        StringBuilder hexString = new StringBuilder(2 * hash.length);
        for (int i = 0; i < hash.length; i++) {
            String hex = Integer.toHexString(0xff & hash[i]);
            if(hex.length() == 1) {
                hexString.append('0');
            }
            hexString.append(hex);
        }
        return hexString.toString();
    }


    @Override public boolean commit() throws LoginException { return true; }
    @Override public boolean abort() throws LoginException { return true; }
    @Override public boolean logout() throws LoginException { return true; }

}