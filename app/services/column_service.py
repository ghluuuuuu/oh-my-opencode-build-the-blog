from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from app.models.column import Column
from app.schemas.column import ColumnCreate, ColumnUpdate


class ColumnService:
    """Service for column/category management."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_all(self, include_inactive: bool = False) -> List[Column]:
        """Get all columns."""
        query = select(Column).options(selectinload(Column.parent)).order_by(Column.sort_order, Column.id)
        if not include_inactive:
            query = query.where(Column.is_active == True)
        result = await self.db.execute(query)
        return list(result.scalars().all())
    
    async def get_tree(self, include_inactive: bool = False) -> List[dict]:
        """Get columns as tree structure."""
        columns = await self.get_all(include_inactive)
        
        # Build tree
        column_dict = {c.id: {"column": c, "children": []} for c in columns}
        tree = []
        
        for c in columns:
            if c.parent_id and c.parent_id in column_dict:
                column_dict[c.parent_id]["children"].append(column_dict[c.id])
            else:
                tree.append(column_dict[c.id])
        
        return tree
    
    async def get_by_id(self, column_id: int) -> Optional[Column]:
        """Get column by ID."""
        result = await self.db.execute(
            select(Column).where(Column.id == column_id)
        )
        return result.scalar_one_or_none()
    
    async def get_by_slug(self, slug: str) -> Optional[Column]:
        """Get column by slug."""
        result = await self.db.execute(
            select(Column).where(Column.slug == slug)
        )
        return result.scalar_one_or_none()
    
    async def create(self, column_data: ColumnCreate) -> Column:
        """Create a new column."""
        column = Column(**column_data.model_dump())
        self.db.add(column)
        await self.db.commit()
        await self.db.refresh(column)
        return column
    
    async def update(self, column_id: int, column_data: ColumnUpdate) -> Optional[Column]:
        """Update a column."""
        column = await self.get_by_id(column_id)
        if not column:
            return None
        
        update_data = column_data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(column, key, value)
        
        await self.db.commit()
        await self.db.refresh(column)
        return column
    
    async def delete(self, column_id: int) -> bool:
        """Delete a column."""
        column = await self.get_by_id(column_id)
        if not column:
            return False
        
        await self.db.delete(column)
        await self.db.commit()
        return True
    
    async def count_articles(self, column_id: int) -> int:
        """Count published articles in a column."""
        from app.models.article import Article
        result = await self.db.execute(
            select(func.count(Article.id)).where(
                Article.column_id == column_id,
                Article.status == "published"
            )
        )
        return result.scalar() or 0