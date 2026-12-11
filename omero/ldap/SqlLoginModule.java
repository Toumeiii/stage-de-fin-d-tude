import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.PreparedStatement;
import java.sql.ResultSet;

import ome.security.auth.PasswordProvider;
import ome.api.IAdmin;
import ome.model.meta.Experimenter;
import ome.model.ExperimenterGroup;
import ome.sys.EventContext;
import ome.system.OmeroContext;

public class SqlLoginModule implements PasswordProvider  {
    private String url = "jdbc:postgresql://localhost:5432/postgres";
    private String user = "postgres";
    private String password = "postgres";
    private String query = "SELECT u.id, u.prenom, u.nom, u.courriel, u.est_actif, u.pwd, l.nom FROM usager_usager u LEFT JOIN usager_laboratoire l ON u.laboratoire_id = l.id WHERE courriel = ?";

    @Override
    public Boolean checkPassword(String user, String password, boolean readOnly) {
         if (user.equals("root")) {
            return null;
        }

        Connection con = null;
        PreparedStatement pstmt = null;
        ResultSet rs = null;

        try {
            Class.forName("org.postgresql.Driver");
            System.out.println("[JAAS_DEBUG] Attempting database connection...");
            con = DriverManager.getConnection(this.url, this.user, this.password);
            System.out.println("[JAAS_DEBUG] Database connection successful!");

            pstmt = con.prepareStatement(this.query);
            pstmt.setString(1, user);
            rs = pstmt.executeQuery();
            
            if(rs.next()) {
                String name = rs.getString(2);
                String surname = rs.getString(3);
                String email = rs.getString(4);
                Boolean isActive = rs.getBoolean(5);
                String pwd = rs.getString(6);
                String lab = rs.getString(7);

                password = hashPassword(password); // hash pwd

                if (isActive && pwd.equals(password)) {
                    if (!readOnly) {
                        CreateUser(name, surname, email, pwd, lab);
                    }
                    return true;
                }
            }
        } catch (Exception e) {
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
        IAdmin svc = (IAdmin) OmeroContext.getInstance("ome.client").getBean("internal-ome.api.IAdmin");
        Experimenter e = null;
        ExperimenterGroup g = null;
        try {
            e = svc.lookupExperimenter(courriel);
            System.out.println("L'utilisateur existe déjà dans OMERO.");
            svc.updateExperimenterWithPassword(e, pwd);

        } catch (Exception ex) {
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

    @Override
    public boolean hasPassword(String user) {
        return !user.equals("root");
    }

    @Override
    public void changePassword(String user, String password) throws PasswordChangeException {

    }

    
}