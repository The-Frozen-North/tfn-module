# TestPlayer is written for current NWNX. The version the server pins keeps
# the player list and CD keys in different structures.
s|^    Server()->m_pcExoAppInternal->m_lstPlayerList.Remove(pPlayer);|    auto* pList = Server()->m_pcExoAppInternal->m_pNWSPlayerList;\n    for (auto* pNode = pList->GetHeadPos(); pNode; pNode = pNode->pNext)\n    {\n        if (pList->GetAtPos(pNode) == pPlayer)\n        {\n            pList->Remove(pNode);\n            break;\n        }\n    }|
s|m_lstPlayerList.Add(pPlayer)|m_pNWSPlayerList->AddTail(pPlayer)|
s|pInfo->m_cCDKey.sPublic = "";|pInfo->m_lstKeys.SetSize(0);|
s|^    pInfo->m_cCDKey.sPublic = sCDKey.c_str();|    CNetLayerPlayerCDKeyInfo key;\n    key.sPublic = sCDKey.c_str();\n    pInfo->m_lstKeys.SetSize(0);\n    pInfo->m_lstKeys.Add(key);|
