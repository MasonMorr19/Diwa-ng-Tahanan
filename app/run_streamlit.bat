    if i >= len(keys):
        # --- BULLETPROOF SUCCESS MESSAGE ---
        if keys:
            msg = f"Tapos na! {st.session_state.right} right. Rose would be proud."
        elif waiting and not everything:
            msg = ("Tapos na for today: today's new cards are started and nothing else is due. "
                   "Come back tomorrow, or raise 'New cards a day'.")
        else:
            msg = "Nothing due here. Tick 'include not-yet-due' to practise anyway."
        
        st.success(msg)
        
        if keys and st.button("Go again"):
            st.session_state.drill_sig = None
            st.rerun()
        return