from pydantic import BaseModel, Field, EmailStr, HttpUrl
from typing import Optional, List, Dict, Any
from datetime import date

class Dataset(BaseModel):
    id: str
    nombre: str
    descripcion: Optional[str] = None
    fecha_carga: date
    registros: int

class EstablecimientoBase(BaseModel):
    d_llave: str
    nom_est: Optional[str] = None
    raz_soc: Optional[str] = None
    cve_scian: Optional[str] = None
    desc_scian: Optional[str] = None
    estr_poc: Optional[str] = None
    tam_empresa: Optional[str] = None
    
    # Address
    tipovial: Optional[str] = None
    nomvial: Optional[str] = None
    numext: Optional[str] = None # Combined numextnum/alf
    numint: Optional[str] = None # Combined numintnum/alf
    colonia: Optional[str] = Field(None, alias="nomb_asent")
    cp: Optional[str] = None
    municipio: Optional[str] = Field(None, alias="nom_mun")
    entidad: Optional[str] = Field(None, alias="nom_ent")
    
    # Geo
    latitud: Optional[float] = Field(None, alias="coord_y")
    longitud: Optional[float] = Field(None, alias="coord_x")
    
    # Contact
    telefono: Optional[str] = Field(None, alias="tel_1")
    email: Optional[str] = Field(None, alias="dir_elec_1")
    website: Optional[str] = Field(None, alias="sitio_web")
    
    # Lead Gen Flags
    needs_website: Optional[bool] = None
    needs_email: Optional[bool] = None
    has_phone: Optional[bool] = None
    
    fecha_alta: Optional[str] = None # Assuming string date from CSV or date object

class Establecimiento(EstablecimientoBase):
    class Config:
        from_attributes = True

class Pagination(BaseModel):
    total: int
    limit: int
    offset: int
    pages: int

class EstablecimientoResponse(BaseModel):
    data: List[Establecimiento]
    pagination: Pagination
    filters_applied: Dict[str, Any]

class StatsResumen(BaseModel):
    total_establecimientos: int
    total_por_tamano: Dict[str, int]
    porcentaje_sin_web: Dict[str, float]
    top_sectores: Dict[str, int]

class StatsEntidad(BaseModel):
    entidad: str
    total: int
    sin_web_count: int
    sin_email_count: int

class StatsSinWeb(BaseModel):
    tamano: str
    total: int
    porcentaje: float
    top_entidades: List[Dict[str, Any]]
