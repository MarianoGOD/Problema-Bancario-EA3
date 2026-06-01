import random

# Importamos el random y la semilla
random.seed(123)

TOTAL_TIME = 480 # 8 horas del servicio
REPLICAS = 10

# Calculo de medias globales 
mean_arrival_retiro = 0.23*1 + 0.40*2 + 0.17*3 + 0.20*3 
mean_arrival_pago = 0.10*1 + 0.20*2 + 0.30*3 + 0.40*4   
global_mean_arrival = 0.70 * mean_arrival_retiro + 0.30 * mean_arrival_pago 

SERVICE_TIMES = {
    'Retiro': {'Rapido': 1, 'Normal': 2, 'Lento': 3, 'Muy lento': 4},
    'Pago': {'Rapido': 3, 'Normal': 3, 'Lento': 5, 'Muy lento': 7}
}

PROBS_RETIRO = {'Rapido': 0.23, 'Normal': 0.40, 'Lento': 0.17, 'Muy lento': 0.20}
PROBS_PAGO = {'Rapido': 0.10, 'Normal': 0.20, 'Lento': 0.30, 'Muy lento': 0.40}

def get_user_type():
    action = 'Retiro' if random.random() < 0.70 else 'Pago'
    r = random.random()
    cum = 0
    probs = PROBS_RETIRO if action == 'Retiro' else PROBS_PAGO
    for t_user, p in probs.items():
        cum += p
        if r < cum:
            return action, t_user
    return action, 'Muy lento' 

def run_sim():
    results = []
    cajero_times = [0, 0, 0]
    cajero_served = [0, 0, 0]
    avg_users = {'Retiro': {k: 0 for k in SERVICE_TIMES['Retiro']}, 'Pago': {k: 0 for k in SERVICE_TIMES['Pago']}}

    print(" RESULTADOS POR REPLICA ")
    for rep in range(REPLICAS):
        events = []
        t = random.expovariate(1.0 / global_mean_arrival)
        while t < TOTAL_TIME:
            action, u_type = get_user_type()
            events.append({'time': t, 'action': action, 'u_type': u_type})
            t += random.expovariate(1.0 / global_mean_arrival)
            
        cashiers_end_time = [[], [], []]
        user_stats = {'Retiro': {k: 0 for k in SERVICE_TIMES['Retiro']}, 'Pago': {k: 0 for k in SERVICE_TIMES['Pago']}}
        
        for ev in events:
            arr_time = ev['time']
            action = ev['action']
            u_type = ev['u_type']
            user_stats[action][u_type] += 1
            avg_users[action][u_type] += 1
            
            for c in range(3):
                cashiers_end_time[c] = [d for d in cashiers_end_time[c] if d > arr_time]
            
            chosen_c = min(range(3), key=lambda c: len(cashiers_end_time[c]))
            start_service = arr_time if len(cashiers_end_time[chosen_c]) == 0 else cashiers_end_time[chosen_c][-1]
            service_dur = random.expovariate(1.0 / SERVICE_TIMES[action][u_type])
            dep_time = start_service + service_dur
            
            cashiers_end_time[chosen_c].append(dep_time)
            cajero_served[chosen_c] += 1
            cajero_times[chosen_c] += service_dur
            
        # Resultados por replica
        retiros = sum(user_stats['Retiro'].values())
        pagos = sum(user_stats['Pago'].values())
        total = len(events)
        print(f"Replica {rep + 1}: Usuarios Retiro = {retiros} | Usuarios Pago = {pagos} | Total Usuarios = {total}")

    print("\n TIEMPO PROMEDIO DE ATENCIÓN POR CAJERO ")
    for c in range(3):
        print(f"Cajero {c+1}: {cajero_times[c]/cajero_served[c]:.2f} minutos")

    print("\n PROMEDIO DIARIO DE USUARIOS POR TIPO ")
    for act in ['Retiro', 'Pago']:
        print(f"\nTipo de acción: {act}")
        for ut in SERVICE_TIMES[act].keys():
            print(f"  - {ut}: {avg_users[act][ut]/REPLICAS:.1f} usuarios")

run_sim()
