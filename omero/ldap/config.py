import psycopg
import hashlib
import logging
# from omero.plugins.password import PasswordProvider
from omero.model import ExperimenterI, LengthI
from omero.sys import ParametersI

log = logging.getLogger("omero.plugins.AuthProvider")

class PostgresAuthProvider(object):
    def __init__(self, ctx):
        self.ctx = ctx
        self.db_config = { 'host': 'localhost', 'port': 5432, 'dbname': 'postgres', 'user': 'postgres', 'password': 'postgres' }
        
    def checkPassword(self, username, password):
        
        if username is 'root':
            return False
        
        conn = None
        try:
            
            conn = psycopg.connect(**self.db_config)
            cur = conn.cursor()
            # line = cur.execute("SELECT id, prenom, nom, courriel, est_actif, laboratoire_id, pwd FROM usager_usager WHERE courriel = %s", (username,)).fetchone()
            line = cur.execute("SELECT u.id, u.prenom, u.nom, u.courriel, u.est_actif, u.pwd, l.nom FROM usager_usager u LEFT JOIN usager_laboratoire l ON u.laboratoire_id = l.id WHERE courriel = %s", (username,)).fetchone()
            
            if line is None:
                return False
            
            user_id, prenom, nom, courriel, est_actif, pwd, labo = line
            
            input_pwd = hashlib.sha256(password.encode()).hexdigest()
            
            if est_actif and input_pwd == pwd:
                ### Create the user if need 
                self.CreateUserInOmero(prenom, nom, labo, courriel)
                return True
            
            return False
            
        except Exception as e:
            log.error("Error connection: %s", e)
            return False
        
        finally:
            if conn:
                conn.close()
                
    def CreateUserInOmero(self, name, lastname, labo, email):
        
        try:
            adminServ = self.ctx.getAdminService()
            
            try:
                experimenter = adminServ.getLookupContext().getExperimenter(email)
                                
            except Exception as e:
                
                new_experimenter = ExperimenterI()
                new_experimenter.setFirstName(LengthI(name))
                new_experimenter.setLastName(LengthI(lastname))
                new_experimenter.setEmail(LengthI(email))
                new_experimenter.setOmeName(LengthI(email))
                
                adminServ.createUser(new_experimenter, 'default')
                log.info("User %s created in OMERO", email)

                
        except Exception as e:
            log.error("Failed to get admin service: %s", e)