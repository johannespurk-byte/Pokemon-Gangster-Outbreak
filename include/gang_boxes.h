#ifndef GUARD_GANG_BOXES_H
#define GUARD_GANG_BOXES_H

// Gangster Outbreak: PC boxes sorted by region (src/gang_boxes.c)
bool32 GangBoxes_FindSlot(u16 species, u8 *boxOut, u8 *posOut);
void GangBoxes_SetNames(bool32 onlyDefaultNames);
void GangBoxes_SortOnce(void);

#endif // GUARD_GANG_BOXES_H
