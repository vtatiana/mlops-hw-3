from app.memory.store import init_schema, save_fact, get_facts, update_fact, delete_fact
from app.memory.search import index_fact, search_memory

def main():
    init_schema()
    fid= save_fact("alice", "Команда предпочитает инструкции для Linux")
    index_fact(fid, "alice", "Команда предпочитает инструкции для Linux")
    print("saved:", fid)

    res= search_memory("alice", "какие инструкции предпочитает команда")
    print("search alice:", res)
    res2= search_memory("boris", "какие инструкции предпочитает команда")
    print("search boris (должно быть пусто):", res2)

    ok= update_fact(fid, "alice", "Команда предпочитает инструкции для Windows")
    print("updated:", ok)
    index_fact(fid, "alice", "Команда предпочитает инструкции для Windows")

    ok2= delete_fact(fid, "alice")
    print("deleted:", ok2)
    print("facts alice after delete:", get_facts("alice"))

if __name__== "__main__":
    main()
