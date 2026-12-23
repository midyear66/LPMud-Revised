/*
 * Login Guard
 *
 * Slows down password guessing. Failed logins are counted in memory:
 *   - per account and address: PAIR_LIMIT failures, then a short lockout
 *   - per account, any address: ACCOUNT_LIMIT failures, then a lockout,
 *     except for the address the player last logged in from
 *
 * There is deliberately no limit per address alone: players coming through
 * the website or the router can all share one address, and a limit there
 * would let one guesser lock out everybody.
 *
 * Called from obj/player.c only. Counters are lost on restart.
 */

#define PAIR_LIMIT      5
#define ACCOUNT_LIMIT   30
#define LOCK_TIME       300     /* Seconds; also how long failures count */
#define MAX_ENTRIES     1000    /* Prune expired entries above this */

/* key : failure count; time when the entry expires */
private mapping failures = ([:2]);

private int from_player() {
    string rest;

    return previous_object()
        && sscanf(object_name(previous_object()), "obj/player#%s", rest) == 1;
}

private int count(string key) {
    if (!member(failures, key))
        return 0;
    if (failures[key, 1] <= time()) {
        failures = m_delete(failures, key);
        return 0;
    }
    return failures[key, 0];
}

private void add_failure(string key) {
    int n;

    n = count(key) + 1;
    failures[key, 0] = n;
    failures[key, 1] = time() + LOCK_TIME;
}

private void prune() {
    foreach (string key : m_indices(failures))
        count(key);
}

/* Return 1 if a login for this account from this address must be refused. */
int query_locked(string who, string ip, string last_ip) {
    if (count(who + "@" + ip) >= PAIR_LIMIT)
        return 1;
    return ip != last_ip && count(who) >= ACCOUNT_LIMIT;
}

void record_failure(string who, string ip) {
    if (!from_player())
        return;
    if (sizeof(failures) > MAX_ENTRIES)
        prune();
    add_failure(who + "@" + ip);
    add_failure(who);
    if (count(who + "@" + ip) == PAIR_LIMIT)
        log_file("LOGIN_LOCK", ctime(time()) + " " + who + " from " + ip + "\n");
}

void record_success(string who, string ip) {
    if (!from_player())
        return;
    failures = m_delete(failures, who + "@" + ip);
}
