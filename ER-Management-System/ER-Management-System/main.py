"""ER Management System - Max Heap"""

from datetime import datetime

# Heap item: (priority_int, arrival_order, patient_id)
heap = []
arrival_counter = 0
patient_id_counter = 0

# patient details storage
patients = {}
HISTORY_FILE = "history.txt"

P1_PRIORITY = 2
P2_PRIORITY = 1

CONDITION_OPTIONS = [
    ("Unconscious", "P1"),
    ("Not Breathing", "P1"),
    ("Severe Bleeding", "P1"),
    ("Severe Chest Pain", "P1"),
    ("Stroke Signs", "P1"),
    ("Major Burn", "P1"),
    ("Brain Injury", "P1"),
    ("Minor Cut", "P2"),
    ("Mild Fever", "P2"),
    ("Headache", "P2"),
    ("Stable Abdominal Pain", "P2"),
    ("General Weakness", "P2"),
]


def priority_to_int(priority):
    """convert label to int"""
    return P1_PRIORITY if priority == "P1" else P2_PRIORITY


def log_history(patient_id, name, condition, priority, action):
    """append event to history"""
    time_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = (
        f"ID: {patient_id} | Name: {name} | Condition: {condition} | "
        f"Priority: {priority} | Action: {action} | Time: {time_str}\n"
    )
    with open(HISTORY_FILE, "a", encoding="utf-8") as f:
        f.write(line)


def choose_condition():
    """menu-select condition"""
    print("\nSelect Condition:")
    for i, (cond, pr) in enumerate(CONDITION_OPTIONS, 1):
        print(f"{i}. {cond} ({pr})")
    while True:
        choice = input("Enter condition number: ").strip()
        if choice.isdigit():
            idx = int(choice)
            if 1 <= idx <= len(CONDITION_OPTIONS):
                return CONDITION_OPTIONS[idx - 1]
        print(f"Invalid input. Enter 1 to {len(CONDITION_OPTIONS)}.")


def has_higher_priority(a, b):
    """compare two heap items"""
    if a[0] != b[0]:
        return a[0] > b[0]
    return a[1] < b[1]


def heapify_up(index):
    """bubble up item"""
    while index > 0:
        parent = (index - 1) // 2
        if has_higher_priority(heap[index], heap[parent]):
            heap[index], heap[parent] = heap[parent], heap[index]
            index = parent
        else:
            break


def heapify_down(index):
    """sift down item"""
    n = len(heap)
    while True:
        left = 2 * index + 1
        right = 2 * index + 2
        highest = index
        if left < n and has_higher_priority(heap[left], heap[highest]):
            highest = left
        if right < n and has_higher_priority(heap[right], heap[highest]):
            highest = right
        if highest == index:
            break
        heap[index], heap[highest] = heap[highest], heap[index]
        index = highest


def is_empty():
    """queue empty check"""
    return len(heap) == 0


def size():
    """current queue size"""
    return len(heap)


def insert_patient(name, condition, priority):
    """admit new patient"""
    global arrival_counter, patient_id_counter
    arrival_counter += 1
    patient_id_counter += 1
    patient_id = patient_id_counter
    heap.append((priority_to_int(priority), arrival_counter, patient_id))
    heapify_up(len(heap) - 1)
    patients[patient_id] = {
        "name": name,
        "condition": condition,
        "priority": priority,
        "arrival": arrival_counter,
        "status": "WAITING",
    }
    log_history(patient_id, name, condition, priority, "ADMITTED")
    print(f"Admitted: {name} | Priority: {priority} | Condition: {condition}")


def remove_patient():
    """treat next patient"""
    if is_empty():
        print("Queue is empty.")
        return None
    heap[0], heap[-1] = heap[-1], heap[0]
    _priority, _arrival, patient_id = heap.pop()
    if heap:
        heapify_down(0)
    patient = patients.get(patient_id)
    if not patient:
        print("Treating: (unknown patient record)")
        return None
    patient["status"] = "TREATED"
    log_history(patient_id, patient["name"], patient["condition"], patient["priority"], "TREATED")
    print(f"Treating: {patient['name']} | Priority: {patient['priority']} | Condition: {patient['condition']}")
    return patient_id


def peek_patient():
    """show next patient"""
    if is_empty():
        print("Queue is empty.")
        return None
    patient_id = heap[0][2]
    patient = patients.get(patient_id)
    if not patient:
        print("Next up: (unknown patient record)")
        return None
    print(f"Next up: {patient['name']} | Priority: {patient['priority']} | Condition: {patient['condition']} | Status: {patient['status']}")
    return patient_id


def _pop_max_from_local_heap(local_heap):
    """pop max from copy"""
    if not local_heap:
        return None
    local_heap[0], local_heap[-1] = local_heap[-1], local_heap[0]
    item = local_heap.pop()
    n = len(local_heap)
    index = 0
    while n > 0:
        left = 2 * index + 1
        right = 2 * index + 2
        highest = index
        if left < n and has_higher_priority(local_heap[left], local_heap[highest]):
            highest = left
        if right < n and has_higher_priority(local_heap[right], local_heap[highest]):
            highest = right
        if highest == index:
            break
        local_heap[index], local_heap[highest] = local_heap[highest], local_heap[index]
        index = highest
    return item


def display_queue(top_k=10):
    """display top-k queue"""
    if is_empty():
        print("Queue is empty.")
        return
    k = min(int(top_k), len(heap))
    local_heap = heap.copy()
    print(f"\nTop {k} patients")
    print(f"{'#':<4} {'Name':<22} {'Priority':<8} {'Condition':<20} {'Status'}")
    print("-" * 74)
    for i in range(1, k + 1):
        item = _pop_max_from_local_heap(local_heap)
        if item is None:
            break
        patient = patients.get(item[2])
        if not patient:
            print(f"{i:<4} {'(unknown)':<22} {'?':<8} {'?':<20} {'?'}")
            continue
        print(f"{i:<4} {patient['name']:<22} {patient['priority']:<8} {patient['condition'][:20]:<20} {patient['status']}")
    print(f"\nPatients in queue: {size()}")


def display_history():
    """show persistent history"""
    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            lines = [line.strip() for line in f if line.strip()]
    except FileNotFoundError:
        lines = []
    if not lines:
        print("No history yet.")
        return
    print("\nHistory (from history.txt)")
    print("-" * 90)
    for line in lines:
        print(line)
    print("-" * 90)
    print(f"Total history records: {len(lines)}")


def reset_system():
    """clear in-memory state"""
    global arrival_counter, patient_id_counter
    heap.clear()
    patients.clear()
    arrival_counter = 0
    patient_id_counter = 0


def run_test_cases():
    """basic sanity tests"""
    reset_system()
    print("\n--- Test 1: Insert + Peek ---")
    insert_patient("Ali Khan", "General Weakness", "P2")
    insert_patient("Sara Ahmed", "Unconscious", "P1")
    insert_patient("Usman Tariq", "Minor Cut", "P2")
    insert_patient("Fatima Noor", "Major Burn", "P1")
    print("Expected next: Sara Ahmed (P1)")
    peek_patient()
    print("\n--- Test 2: Remove in order ---")
    print("Expected: Sara, Fatima, Ali, Usman")
    remove_patient()
    remove_patient()
    remove_patient()
    remove_patient()
    print("\n--- Test 3: Remove from empty queue ---")
    remove_patient()
    print("\nAll test cases done.")


def main_menu():
    """simple CLI menu"""
    print("Hospital ER Management System\n")
    while True:
        print("\n1. Admit Patient")
        print("2. Treat Next Patient")
        print("3. View Next Patient")
        print("4. Display Queue (Top K)")
        print("5. View History")
        print("6. Run Test Cases")
        print("7. Exit")
        print(f"Patients in queue: {size()}")
        choice = input("\nChoice: ").strip()
        if choice == "1":
            name = input("Name: ").strip()
            condition, priority = choose_condition()
            insert_patient(name, condition, priority)
        elif choice == "2":
            remove_patient()
        elif choice == "3":
            peek_patient()
        elif choice == "4":
            top_k = input("Show top how many? (default 10): ").strip()
            display_queue(10 if top_k == "" else top_k)
        elif choice == "5":
            display_history()
        elif choice == "6":
            run_test_cases()
        elif choice == "7":
            print("Goodbye.")
            break
        else:
            print("Invalid choice.")


if __name__ == "__main__":
    main_menu()
