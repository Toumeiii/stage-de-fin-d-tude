from ldap3 import Server, Connection, ALL, MODIFY_REPLACE

def sync_users_to_ldap(firstname, lastname, email, laboratory, affiliation, pwd):

    # LDAP server configuration
    ldap_server = '172.16.157.170'
    ldap_user = 'cn=admin,dc=beluga-cloud'
    ldap_password = '******'

    server = Server(ldap_server, get_info=ALL)
    con = Connection(server, user=ldap_user, password=ldap_password ,auto_bind=True)

    if not con.search('ou=users,dc=beluga-cloud', f'(cn={email})'):
        con.add(f'cn={email},ou=users,dc=beluga-cloud',
                ['inetOrgPerson', 'organizationalPerson', 'person', 'top'], {
            'cn' : email, #
            'givenName' : firstname, #
            'sn' : lastname, #
            'mail' : email, #
            'userPassword' : pwd, #
            'o': affiliation, #
            'ou' : laboratory #
        })
        if con.result['description'] != 'success':
            print(f"Failed to add user {email} to LDAP: {con.result['message']}")
    else:
        con.modify(f'cn={email},ou=users,dc=beluga-cloud', {
            'cn' : [(MODIFY_REPLACE, [email])],
            'givenName' : [(MODIFY_REPLACE, [firstname])],
            'sn' : [(MODIFY_REPLACE, [lastname])],
            'mail' : [(MODIFY_REPLACE, [email])],
            'userPassword' : [(MODIFY_REPLACE, [pwd])],
            'o': [(MODIFY_REPLACE, [affiliation])],
            'ou' : [(MODIFY_REPLACE, [laboratory])]
        })
    con.unbind()